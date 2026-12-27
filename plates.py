# Several foods in one photo (a bento, a cafeteria plate): cut the photo into regions and name every region. Pre-trained
# models only: SAM 2.1 (Meta, Apache-2.0) for the regions and Chinese-CLIP for the names. The chat page adds up the
# nutrition (chat.py, POST /api/chat).
#
#   1. SAM cuts the photo at a grid of points and every region is named; the surest ones make up the meal.
#   2. The part of the photo with these foods is enlarged and SAM draws every region again there, for a closer outline
#      (PlateReader.redraw).
#   3. Foods without a clear edge (greens, pickles) are missed by single points: small windows over the enlarged part are
#      named, and neighbouring ones with the same food that no region covers go to SAM as one prompt with several points
#      (PlateReader.fill).
#
#   PlateReader(index, side_dishes).several(recognition) -> whether the photo shows several foods
#   PlateReader(index, side_dishes).read(photo)          -> {"items": [...], "regions": number of regions looked at}
#
# The foods are those of data/side_dishes.json (catalog.load_side_dishes). They are no recipes and never a search result.

import hashlib
import json
import threading

import numpy as np
from PIL import Image
from scipy import ndimage

import catalog

REGIONS, PHOTOS = "plate_regions.npz", "plate_photos.json"   # the examples, in data/
RESULTS = "plate_results.json"   # what the program found on the same photos (tools/plate_regions.py --results), for evaluate.py
BACKGROUND = "bg"
RICE = "side-rice"
MODEL = "chinese-clip"
SAME_MODEL = ("chinese-clip", "chinese-clip-mix")   # search models whose vectors start with those of MODEL
BENTO_TEXTS = ["一張便當的照片", "一張台灣便當，有飯和很多配菜的照片", "一張自助餐的一盤菜的照片", "一張餐盒裡有好幾種菜的照片",
               "一張排骨便當的照片", "一張雞腿便當的照片"]

# Masks are small pictures of the photo or of its enlarged part, MASK x MASK, whatever its shape.
MASK = 256
MIN_QUALITY = 0.6      # masks the model itself rates lower are not looked at
MIN_STABLE = 0.75
SMALLEST, LARGEST = 0.006, 0.6   # share of the photo a region can cover
SAME = 0.7             # two masks sharing more than this (intersection over union) are the same region
MOST_REGIONS, MOST_FOODS, MOST_PARTS, MOST_POINTS = 40, 12, 4, 6
# Chosen on 23 of the 45 bento photos, checked on the other 22 (py evaluate.py --plate).
SCALE = 100            # sharpness of the shares (softmax)
EXAMPLE_WEIGHT = 0.6   # the closest example next to the name of the food
NO_EXAMPLE = 0.3       # similarity used for a food without examples
LEAST_SHARE = 0.5      # a region is only used when one food has at least this share
SURE = 0.8             # below this the page says 「不太確定」
OVERLAP = 0.5          # a region that is covered more than this by surer ones is left out
LARGEST_FOOD = 0.45    # a food never covers more of the photo
FRAME_BORDER, FRAME_WHOLE = 0.2, 0.8    # the enlarged part: border around the foods, the whole photo above this share of it
REDRAWN = 0.5          # a region drawn again must share this much with the first one, else that one stays
HINTS = 3              # points inside a region that is drawn again
WINDOW, WINDOW_STEP = 0.24, 0.62        # windows that look for missed foods: part of the shorter side, distance in windows
MISSED_SHARE, MISSED_FREE = 0.45, 0.5   # a window shows a missed food: its share, and the part of it that no region covers
ONE_WINDOW, MORE_WINDOWS = 0.75, 0.5    # least share of a region cut out for one window, for several
SMALLEST_MISSED, LARGEST_MISSED = 0.004, 0.6   # share of the enlarged part such a region covers
REACH = 0.8            # it ends this many windows away from its windows
SMALL_BELOW, LARGE_ABOVE = 0.6, 1.6   # area next to the usual area of the food
SEVERAL = -0.05        # see PlateReader.several


# ---------- cutting the photo ----------

class Segmenter:
    # SAM 2.1 (the smallest model, 156 MB): masks for a grid of points over the whole photo.
    MODEL = "facebook/sam2.1-hiera-tiny"
    REVISION = "de431c4043854a71d8101e17995dfe596bf101a5"
    SIDE = 1024            # the photo size the model works with
    GRID = 12              # points per side
    BATCH = 8              # points per run: more needs a lot of memory
    MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)

    def __init__(self, device=None):
        from encoders import pick_device
        from transformers import Sam2Model
        from transformers.utils import logging as messages
        self.device = pick_device(device)
        # The files are those of the video model; its picture part is loaded here, which the library warns about.
        level = messages.get_verbosity()
        messages.set_verbosity_error()
        try:
            self.model = Sam2Model.from_pretrained(self.MODEL, revision=self.REVISION).to(self.device).eval()
        finally:
            messages.set_verbosity(level)

    def look(self, image):
        # What the model sees in the picture; needed once for all its masks.
        import torch
        pixels = np.asarray(image.convert("RGB").resize((self.SIDE, self.SIDE), Image.BILINEAR), dtype=np.float32) / 255
        pixels = ((pixels - np.array(self.MEAN, np.float32)) / np.array(self.STD, np.float32)).transpose(2, 0, 1)
        with torch.inference_mode():
            return self.model.get_image_embeddings(torch.from_numpy(pixels)[None].to(self.device))

    def masks(self, seen):
        # (masks, quality) at a grid of points: MASK x MASK pictures, above 0 inside the region, and how sure the model is of
        # each (0 to 1). seen: look(image).
        import torch
        steps = (np.arange(self.GRID) + 0.5) / self.GRID * self.SIDE
        points = np.stack(np.meshgrid(steps, steps), axis=-1).reshape(-1, 2).astype(np.float32)
        masks, quality = [], []
        with torch.inference_mode():
            for start in range(0, len(points), self.BATCH):
                batch = torch.from_numpy(points[start:start + self.BATCH])[None, :, None].to(self.device)
                output = self.model(input_points=batch, input_labels=torch.ones(batch.shape[:3], dtype=torch.long, device=self.device),
                                    image_embeddings=seen, multimask_output=True)
                logits = output.pred_masks[0].flatten(0, 1)
                # A mask that hardly changes with the cut-off has a clear edge.
                stable = (logits > 1).sum((1, 2)) / (logits > -1).sum((1, 2)).clamp(min=1)
                scores = output.iou_scores[0].flatten()
                keep = (scores > MIN_QUALITY) & (stable > MIN_STABLE)
                masks.append(logits[keep].float().cpu().numpy())
                quality.append((scores * stable)[keep].float().cpu().numpy())
        return np.concatenate(masks), np.concatenate(quality)

    def mask_of(self, seen, points, first=None):
        # One mask for the food that lies below all of the points (x, y in parts of the picture, 0 to 1). first: a mask of the
        # same food that is to be drawn again.
        import torch
        hints = {}
        if first is not None:
            rows, columns = np.nonzero(first)
            box = [columns.min(), rows.min(), columns.max() + 1, rows.max() + 1]
            hints = {"input_boxes": torch.tensor([[box]], dtype=torch.float32, device=self.device) / MASK * self.SIDE,
                     "input_masks": torch.from_numpy(np.where(first, 8, -8).astype(np.float32))[None, None].to(self.device)}
        points = torch.tensor(points, dtype=torch.float32, device=self.device)[None, None] * self.SIDE
        with torch.inference_mode():
            output = self.model(input_points=points, input_labels=torch.ones(points.shape[:3], dtype=torch.long, device=self.device),
                                image_embeddings=seen, multimask_output=points.shape[2] < 2 and first is None, **hints)
        return output.pred_masks[0, 0, int(output.iou_scores[0, 0].argmax())].float().cpu().numpy()


def prompts(names):
    return [f"便當裡的{name}" for name in names]


def distinct_masks(masks, quality, smallest=SMALLEST, largest=LARGEST, same=SAME):
    # The masks of a useful size without repetitions, best first: positions in `masks`.
    if not len(masks):
        return []
    flat = masks.reshape(len(masks), -1).astype(np.float32)
    area = flat.mean(axis=1)
    order = [int(number) for number in np.argsort(-quality, kind="stable") if smallest < area[number] < largest]
    kept = []
    for number in order:
        if kept:
            shared = flat[kept] @ flat[number]
            joined = (area[kept] + area[number]) * flat.shape[1] - shared
            if (shared > same * joined).any():
                continue
        kept.append(number)
    return kept


def tidy(mask, smooth=1.2, crumb=0.15, hole=0.1):
    # The region of a mask of the segmenter with a smooth edge, without crumbs and small holes.
    region = ndimage.binary_opening(ndimage.gaussian_filter(np.clip(mask, -6, 6).astype(np.float32), smooth) > 0)
    parts, number = ndimage.label(region)
    if not number:
        return region
    area = np.bincount(parts.ravel())[1:]
    region = np.isin(parts, 1 + np.nonzero(area >= crumb * area.max())[0])
    holes, _ = ndimage.label(~region)
    area = np.bincount(holes.ravel())
    small = area < hole * region.sum()
    small[np.concatenate([[0], holes[0], holes[-1], holes[:, 0], holes[:, -1]])] = False   # the region itself, and what is open to the outside
    return region | small[holes]


def cut_out(image, mask, plain=235, border=0.08):
    # Two pictures of a region: its box in the photo, and the same with everything around the region in plain grey.
    width, height = image.size
    rows, columns = np.nonzero(mask)
    left, right = columns.min() / MASK * width, (columns.max() + 1) / MASK * width
    top, bottom = rows.min() / MASK * height, (rows.max() + 1) / MASK * height
    extra = border * max(right - left, bottom - top)
    box = (max(0, int(left - extra)), max(0, int(top - extra)), min(width, int(right + extra)), min(height, int(bottom + extra)))
    cover = Image.fromarray(mask.astype(np.uint8) * 255).resize((width, height), Image.BILINEAR)
    grey = Image.composite(image, Image.new("RGB", (width, height), (plain,) * 3), cover)
    return image.crop(box), grey.crop(box)


def largest_part(mask):
    # Only the largest connected part of a mask (4 neighbours).
    parts, number = ndimage.label(mask)
    return parts == 1 + np.argmax(np.bincount(parts.ravel())[1:]) if number else np.zeros_like(mask)


def outline(mask, tolerance=1.2, frame=(0, 0, 1, 1)):
    # The outer edge of the largest part of a mask as points (x, y) in thousandths of the photo, for the page to draw.
    # frame: the part of the photo the mask stands for (left, top, right, bottom, 0 to 1).
    part = np.pad(largest_part(mask), 1)
    if not part.any():
        return []
    row, column = (int(value) for value in np.argwhere(part)[0])
    # Walk along the pixel corners with the region on the right hand, starting at the top left corner of the first pixel.
    start = position = (row, column)
    heading, points = (0, 1), []
    for _ in range(4 * part.size):
        points.append(position)
        position = (position[0] + heading[0], position[1] + heading[1])
        # The pixels ahead on the left and on the right of this corner.
        side = (heading[1], -heading[0])
        ahead_right = part[position[0] + min(0, heading[0] + side[0]), position[1] + min(0, heading[1] + side[1])]
        ahead_left = part[position[0] + min(0, heading[0] - side[0]), position[1] + min(0, heading[1] - side[1])]
        if ahead_left and ahead_right:
            heading = (-side[0], -side[1])
        elif not ahead_right:
            heading = side
        if position == start and heading == (0, 1):
            break
    kept = simplify(np.array(points, dtype=np.float32), tolerance)
    left, top, right, bottom = frame
    return [[int(round((left + (x - 1) / mask.shape[1] * (right - left)) * 1000)),
             int(round((top + (y - 1) / mask.shape[0] * (bottom - top)) * 1000))] for y, x in kept]


def pieces(masks, gap=2, least=0.06):
    # The regions of one food as it is drawn: touching ones together, the largest first.
    together = ndimage.binary_closing(np.pad(masks.any(axis=0), gap), iterations=gap)[gap:-gap, gap:-gap]
    parts, number = ndimage.label(together)
    area = np.bincount(parts.ravel(), minlength=number + 1)[1:]
    return [parts == 1 + part for part in np.argsort(-area, kind="stable")[:MOST_PARTS] if area[part] >= least * area.max()]


def separate(masks):
    # How many of the regions are different pieces: the yolk inside an egg is none of its own.
    kept = []
    for mask in sorted(masks, key=lambda mask: -mask.sum()):
        if not any((mask & other).sum() > OVERLAP * mask.sum() for other in kept):
            kept.append(mask)
    return len(kept)


class Windows:
    # Small overlapping square windows over a picture. cells: the window every pixel of a mask belongs to.
    def __init__(self, size, window, step):
        width, height = size
        self.side = window * min(width, height)
        self.columns, self.rows = (max(3, round(length / (step * self.side))) for length in (width, height))
        self.middle = [((column + 0.5) / self.columns, (row + 0.5) / self.rows) for row in range(self.rows) for column in range(self.columns)]
        middle = (np.arange(MASK) + 0.5) / MASK
        self.cells = (middle * self.rows).astype(int)[:, None] * self.columns + (middle * self.columns).astype(int)[None]

    def pictures(self, image, numbers):
        width, height = image.size
        half = self.side / 2
        return [image.crop((int(max(0, x * width - half)), int(max(0, y * height - half)),
                            int(min(width, x * width + half)), int(min(height, y * height + half))))
                for x, y in (self.middle[number] for number in numbers)]

    def free(self, covered):
        # Whether most of the pixels of every window lie outside of a mask.
        size = len(self.middle)
        return np.bincount(self.cells[~covered], minlength=size) / np.bincount(self.cells.ravel(), minlength=size) > MISSED_FREE

    def near(self, windows, reach=REACH):
        # The pixels at most `reach` windows away from some windows.
        return ndimage.distance_transform_edt(~np.isin(self.cells, windows), sampling=(self.rows / MASK, self.columns / MASK)) <= reach

    def points(self, windows, free):
        # One point per window: the free pixel closest to the middle of its free part.
        points = []
        for window in windows[:MOST_POINTS]:
            rows, columns = np.nonzero((self.cells == window) & free)
            if len(rows):
                best = int(np.argmin((rows - rows.mean()) ** 2 + (columns - columns.mean()) ** 2))
                points.append(((columns[best] + 0.5) / MASK, (rows[best] + 0.5) / MASK))
        return points


def food_frame(region, size):
    # The part of the photo to enlarge (left, top, right, bottom, 0 to 1): the foods with a border around them, or the whole
    # photo when that is most of it. region: a mask of the whole photo.
    width, height = size
    rows, columns = np.nonzero(region)
    if not len(rows):
        return 0.0, 0.0, 1.0, 1.0
    left, right, top, bottom = columns.min() / MASK, (columns.max() + 1) / MASK, rows.min() / MASK, (rows.max() + 1) / MASK
    border = FRAME_BORDER * max((right - left) * width, (bottom - top) * height)
    left, right = max(0.0, left - border / width), min(1.0, right + border / width)
    top, bottom = max(0.0, top - border / height), min(1.0, bottom + border / height)
    return (0.0, 0.0, 1.0, 1.0) if (right - left) * (bottom - top) > FRAME_WHOLE else (float(left), float(top), float(right), float(bottom))


def enlarged(mask, frame):
    # A mask of the whole photo as a mask of a part of it.
    box = [side * MASK for side in frame]
    return np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).resize((MASK, MASK), Image.BILINEAR, box=box)) > 127


def inner_points(mask, number=HINTS):
    # Points well inside a region (x, y, 0 to 1), away from each other.
    depth = ndimage.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1]
    free, points = depth.copy(), []
    rows, columns = np.ogrid[:MASK, :MASK]
    while len(points) < number:
        row, column = np.unravel_index(int(free.argmax()), free.shape)
        if points and free[row, column] < 2:
            break
        points.append(((column + 0.5) / MASK, (row + 0.5) / MASK))
        free[(rows - row) ** 2 + (columns - column) ** 2 < (1.2 * depth[row, column]) ** 2] = 0
    return points


def missed_foods(windows, shares, covered):
    # Neighbouring windows with the same food that no region covers: [(food, window numbers, the surest first)].
    food, share = shares[:, :-1].argmax(axis=1), shares[:, :-1].max(axis=1)
    free = windows.free(covered) & (share >= MISSED_SHARE)
    found = []
    for name in np.unique(food[free]):
        groups, number = ndimage.label((free & (food == name)).reshape(windows.rows, windows.columns), np.ones((3, 3)))
        for group in range(1, number + 1):
            members = np.nonzero(groups.ravel() == group)[0]
            found.append((int(name), members[np.argsort(-share[members], kind="stable")]))
    return found


def simplify(points, tolerance):
    # Leave out the points that lie closer than `tolerance` to the line between their neighbours (Douglas-Peucker).
    keep = np.zeros(len(points), dtype=bool)
    far = int(np.argmax(np.linalg.norm(points - points[0], axis=1)))
    keep[[0, far]] = True
    closed = np.concatenate([points, points[:1]])
    stack = [(0, far), (far, len(points))]
    while stack:
        first, last = stack.pop()
        if last - first < 2:
            continue
        line = closed[last] - closed[first]
        offset = closed[first + 1:last] - closed[first]
        length = np.linalg.norm(line)
        distance = np.abs(line[0] * offset[:, 1] - line[1] * offset[:, 0]) / length if length else np.linalg.norm(offset, axis=1)
        worst = int(np.argmax(distance))
        if distance[worst] > tolerance:
            middle = first + 1 + worst
            keep[middle] = True
            stack += [(first, middle), (middle, last)]
    return points[keep]


# ---------- naming the regions ----------

def unit(vectors):
    return vectors / np.maximum(np.linalg.norm(vectors, axis=-1, keepdims=True), 1e-9)


class Examples:
    # Labelled regions of bento photos by other people (data/plate_regions.npz, credits in data/plate_photos.json), kept as
    # vectors: a region of a new photo is named by its closest examples together with the names of the foods. Nothing is
    # trained. label: position in `foods`, len(foods) for the background, -1 for regions nobody could name for sure.
    def __init__(self, foods, folder=catalog.DATA):
        stored = np.load(folder / REGIONS)
        self.photos = json.loads((folder / PHOTOS).read_text(encoding="utf-8"))["photos"]
        self.foods = list(foods)
        self.box, self.grey = (unit(stored[name].astype(np.float32)) for name in ("box", "grey"))
        self.whole = unit(stored["whole"].astype(np.float32))
        self.masks = np.unpackbits(stored["masks"], axis=-1).astype(bool)
        self.quality = stored["quality"].astype(np.float32)
        self.photo = stored["photo"].astype(int)
        self.photographer = np.array([photo["author"].split(" from ")[0] for photo in self.photos])
        names = [label for photo in self.photos for label in photo["regions"]]
        self.label = np.array([self.foods.index(name) if name in self.foods else len(self.foods) if name == BACKGROUND else -1 for name in names])
        self.centres = [self.box.mean(axis=0), self.grey.mean(axis=0)]
        self.centred = [unit(self.box - self.centres[0]), unit(self.grey - self.centres[1])]
        # Vectors of the names, to start without encoding them again.
        self.texts = dict(zip(stored["texts"].tolist(), unit(stored["text_vectors"].astype(np.float32))))

    def closest(self, box, grey, skip=None):
        # Similarity of every region to the closest example of every food and of the background (last column), the mean of
        # both pictures; NaN for a food without examples. skip[region, example]: examples that do not count (evaluation:
        # the photos of the same photographer).
        result = np.full((len(box), len(self.foods) + 1), np.nan, dtype=np.float32)
        found = []
        for vectors, centre, examples in zip((box, grey), self.centres, self.centred):
            similarity = unit(vectors - centre) @ examples.T
            found.append(similarity if skip is None else np.where(skip, -np.inf, similarity))
        for label in np.unique(self.label[self.label >= 0]):
            members = self.label == label
            best = sum(similarity[:, members].max(axis=1) for similarity in found) / 2
            result[:, label] = np.where(np.isfinite(best), best, np.nan)
        return result


def region_shares(names, examples):
    # How likely every region is each food (last column: background); every row adds up to 1. names: similarity to the names.
    # examples: Examples.closest.
    values = SCALE * (names + EXAMPLE_WEIGHT * np.where(np.isnan(examples), NO_EXAMPLE, examples))
    values = np.exp(values - values.max(axis=1, keepdims=True))
    return values / values.sum(axis=1, keepdims=True)


def choose_regions(masks, quality, shares):
    # The regions that make up the photo: the surest first, leaving out what is already covered. Returns
    # {food (column of shares): [region numbers]}, the surest food first.
    flat = masks.reshape(len(masks), -1).astype(np.float32)
    area = flat.mean(axis=1)
    food = shares[:, :-1]
    best, share = food.argmax(axis=1), food.max(axis=1)
    covered, chosen = np.zeros(flat.shape[1], dtype=np.float32), {}
    for number in np.argsort(-share * quality * area ** 0.2, kind="stable"):
        if share[number] < LEAST_SHARE or area[number] > LARGEST_FOOD or flat[number] @ covered > OVERLAP * flat[number].sum():
            continue
        covered = np.maximum(covered, flat[number])
        chosen.setdefault(int(best[number]), []).append(int(number))
    return chosen


def portion_of(share, usual):
    # small, medium or large from the part of the food on the photo that is this one, next to the usual part.
    ratio = share / usual if usual else 1.0
    return "small" if ratio < SMALL_BELOW else "large" if ratio > LARGE_ABOVE else "medium"


def egg_count(regions):
    # Bento eggs are cut in halves: two pieces are one egg.
    return float(max(1, (regions + 1) // 2))


def settings_mark(sides, folder=catalog.DATA):
    # Changes with everything that decides what is found on a photo: the numbers above, the names of the foods and the examples.
    numbers = {name: value for name, value in globals().items() if name.isupper() and isinstance(value, (int, float))}
    cutting = {name: value for name, value in vars(Segmenter).items() if name.isupper()}
    names = [(side["id"], side["names"], side["cover"]) for side in sides]
    settings = json.dumps([numbers, cutting, names], ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(settings + (folder / REGIONS).read_bytes()).hexdigest()[:16]


# ---------- reading a photo ----------

class PlateReader:
    # index: retrieval.ClipIndex (its photo model names the regions). side_dishes: catalog.load_side_dishes.
    # segmenter, examples: for tests; the real ones are loaded at the first bento photo.
    def __init__(self, index, side_dishes, segmenter=None, examples=None):
        self.index = index
        self.sides = side_dishes["sides"]
        self.background = side_dishes["background"]
        self.segmenter = segmenter
        self.examples = examples
        self.encoder = None
        self.names = None
        self.lock = threading.Lock()      # the names and examples
        self.cutting = threading.Lock()   # the segmenter: a photo of one dish never waits for it

    def model(self):
        # The small Chinese-CLIP model names the regions, whatever model the search uses: with the examples it is as good as
        # the large one and five times faster.
        if self.encoder is None:
            encoder = self.index.encoder
            self.encoder = getattr(encoder, "parts", [encoder])[0]
            if self.encoder.name != MODEL:
                from encoders import make_encoder
                self.encoder = make_encoder(MODEL)
        return self.encoder

    def prepare(self):
        if self.examples is None:
            self.examples = Examples([side["id"] for side in self.sides])
        if self.names is None:
            foods = np.stack([unit(self.text_vectors(prompts(side["names"])).mean(axis=0)) for side in self.sides])
            self.names = foods, self.text_vectors(prompts(self.background))

    def load(self):
        # Everything a bento photo needs, before the first one comes (app.py does this in the background).
        with self.lock:
            self.prepare()
            self.model()
        with self.cutting:
            if self.segmenter is None:
                self.segmenter = Segmenter()

    def text_vectors(self, texts):
        # Only names that are not stored with the examples need the model.
        missing = [text for text in texts if text not in self.examples.texts]
        if missing:
            self.examples.texts.update(zip(missing, unit(self.model().encode_texts(missing))))
        return np.stack([self.examples.texts[text] for text in texts])

    def shares(self, box, grey, skip=None):
        # box, grey: vectors of the two pictures of every region (cut_out). Similarity to the name of every food, then to the
        # most similar name of the background, together with the closest examples: see region_shares.
        foods, background = self.names
        names = [np.concatenate([vectors @ foods.T, (vectors @ background.T).max(axis=1, keepdims=True)], axis=1) for vectors in (box, grey)]
        return region_shares(sum(names) / 2, self.examples.closest(box, grey, skip))

    def several(self, recognition):
        # Whether a photo shows a bento or a plate with several foods. recognition: ClipIndex.recognize. Only with the
        # Chinese-CLIP models; with others the page's button cuts the photo.
        vectors = recognition.get("vectors")
        if vectors is None or self.index.model not in SAME_MODEL:
            return False
        with self.lock:
            self.prepare()
            return bool(self.several_scores(np.asarray(vectors)[:1])[0] > SEVERAL)

    def several_scores(self, vectors, same_bento=None, same_photo=None):
        # How much closer every photo is to the bento photos (and the word 「便當」) than to the photos (and names) of the
        # dishes. same_bento, same_photo [photo, stored photo]: pairs that do not count (evaluation).
        size = self.examples.whole.shape[1]
        photos, dishes, names = (unit(np.asarray(rows)[:, :size]) for rows in (vectors, self.index.photo_vectors, self.index.dish_prompt_vectors))
        total = 0
        for sign, stored, texts, same in ((1, self.examples.whole, self.text_vectors(BENTO_TEXTS), same_bento), (-1, dishes, names, same_photo)):
            similarity = photos @ stored.T
            if same is not None:
                similarity = np.where(same, -1, similarity)
            total = total + sign * (similarity.max(axis=1) + (photos @ texts.T).max(axis=1))
        return total

    def region_shares_of(self, image, regions, skip=None):
        pictures = [cut_out(image, region) for region in regions]
        box, grey = (unit(self.model().encode_images([pair[number] for pair in pictures])) for number in (0, 1))
        return self.shares(box, grey, skip)

    def window_shares(self, image, windows, covered, skip=None):
        # Only the windows that are not covered are looked at, the others count as background.
        shares = np.zeros((len(windows.middle), len(self.sides) + 1), dtype=np.float32)
        shares[:, -1] = 1
        free = np.nonzero(windows.free(covered))[0]
        if len(free):
            vectors = unit(self.model().encode_images(windows.pictures(image, free)))
            shares[free] = self.shares(vectors, vectors, skip)
        return shares

    def redraw(self, seen, region):
        # The same region with a closer outline. seen: what the segmenter sees of the enlarged part, region: a mask of it.
        again = tidy(self.segmenter.mask_of(seen, inner_points(region), region))
        if (again & region).sum() >= REDRAWN * (again | region).sum():
            return again
        again = tidy(np.where(region, 6, -6))
        return again if again.any() else region

    def fill(self, image, seen, windows, window_shares, covered, skip=None):
        # The foods that no region covers: SAM cuts them out with several points at once and they are named again. Returns
        # (regions, shares).
        found = []
        for food, members in missed_foods(windows, window_shares, covered):
            points = windows.points(members, ~covered)
            region = tidy(self.segmenter.mask_of(seen, points)) & windows.near(members) & ~covered if points else covered[:0]
            if SMALLEST_MISSED <= region.sum() / covered.size <= LARGEST_MISSED:
                found.append((food, members, region))
        if not found:
            return [], []
        named = self.region_shares_of(image, [region for *_, region in found], skip)
        rows = [(window_shares[members[0]] + own) / 2 for (_, members, _), own in zip(found, named)]
        regions, shares = [], []
        for number in np.argsort([-row[food] for (food, *_), row in zip(found, rows)], kind="stable"):
            food, members, region = found[number]
            region = region & ~covered
            if rows[number][food] < (MORE_WINDOWS if len(members) > 1 else ONE_WINDOW) or region.mean() < SMALLEST_MISSED:
                continue
            covered = covered | region
            regions.append(region)
            # Kept as the food of its windows, even when its own pictures look more like another one.
            shares.append(np.where(np.arange(len(rows[number])) == food, rows[number], np.minimum(rows[number], rows[number][food] * 0.999)))
        return regions, shares

    def read(self, photo, bento=True, skip=None):
        # photo: data URL or PIL image. Returns {"items": [...], "regions": number of regions looked at}; every item has the
        # side id, portion, count, outlines (points in thousandths of the photo), other likely foods and whether it is sure.
        # bento: rice that is not on the photo is added (it lies under the other food). skip[example]: examples that do not
        # count (evaluation: those of the same photographer).
        from retrieval import read_photo
        image = photo if isinstance(photo, Image.Image) else read_photo(photo)
        image = image.convert("RGB")
        self.load()
        skip = None if skip is None else np.asarray(skip)[None]
        with self.cutting:
            seen = self.segmenter.look(image)
            masks, quality = self.segmenter.masks(seen)
            masks = masks > 0
            kept = distinct_masks(masks, quality)[:MOST_REGIONS]
            masks, quality = masks[kept], quality[kept]
            shares = self.region_shares_of(image, masks, skip) if kept else np.zeros((0, len(self.sides) + 1), dtype=np.float32)
            found = dict(list(choose_regions(masks, quality, shares).items())[:MOST_FOODS]) if kept else {}
            # With a single food the rest of the meal may lie anywhere on the photo.
            eaten = [number for numbers in found.values() for number in numbers]
            frame = food_frame(masks[eaten].any(axis=0), image.size) if len(found) > 1 else (0.0, 0.0, 1.0, 1.0)
            if frame != (0.0, 0.0, 1.0, 1.0):
                width, height = image.size
                image = image.crop((int(frame[0] * width), int(frame[1] * height), int(frame[2] * width), int(frame[3] * height)))
                seen = self.segmenter.look(image)
            regions = [self.redraw(seen, enlarged(masks[number], frame)) for number in eaten]
            chosen, shares = {}, shares[eaten]
            for food, numbers in found.items():
                chosen[food] = [eaten.index(number) for number in numbers]
            covered = np.any([*regions, np.zeros((MASK, MASK), dtype=bool)], axis=0)
            windows = Windows(image.size, WINDOW, WINDOW_STEP)
            more, more_shares = self.fill(image, seen, windows, self.window_shares(image, windows, covered, skip), covered, skip)
        for region, row in zip(more, more_shares):
            chosen.setdefault(int(row[:-1].argmax()), []).append(len(regions))
            regions, shares = regions + [region], np.concatenate([shares, row[None]])
        if not chosen:
            return {"items": [], "regions": len(kept)}
        chosen = dict(sorted(chosen.items(), key=lambda food: -shares[food[1], food[0]].max()))
        return {"items": self.items(np.stack(regions), shares, chosen, bento, frame), "regions": len(kept) + len(more)}

    def items(self, masks, shares, chosen, bento=True, frame=(0, 0, 1, 1)):
        foods = list(chosen.items())[:MOST_FOODS]
        area = {food: float(masks[regions].any(axis=0).mean()) for food, regions in foods}
        usual = {food: self.sides[food]["cover"] for food, _ in foods}
        items = []
        for food, regions in foods:
            side = self.sides[food]
            likely = np.argsort(-shares[regions, :-1].max(axis=0), kind="stable")
            count = side["count"]
            items.append({"id": side["id"], "count": egg_count(separate(masks[regions])) if count else 1.0,
                          "portion": "medium" if count or len(foods) < 2 else
                          portion_of(area[food] / sum(area.values()), usual[food] / sum(usual.values())),
                          "outlines": [points for points in (outline(piece, frame=frame) for piece in pieces(masks[regions])) if len(points) > 2],
                          "others": [self.sides[other]["id"] for other in likely if other != food][:4],
                          "sure": bool(shares[regions, food].max() >= SURE)})
        if bento and len(items) > 1 and not any(self.sides[food]["group"] == "主食" for food, _ in foods):
            items.append({"id": RICE, "count": 1.0, "portion": "medium", "outlines": [], "others": [], "sure": False, "hidden": True})
        return items
