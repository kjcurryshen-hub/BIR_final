// What was eaten on each day, for 「今天」 on the 算這一餐 page. Only kept in this browser (localStorage). Every food is saved
// with its numbers, so the record stays the same when the food data changes.
const DayLog = (() => {
  const SLOTS = { breakfast: "早餐", lunch: "午餐", dinner: "晚餐", snack: "點心宵夜" };
  const MAIN = ["breakfast", "lunch", "dinner"];
  const KEYS = ["kcal", "protein", "fat", "carbs"];
  const GOAL = 2000;   // the reference value of the nutrition labels, as in chat.py
  const GOAL_RANGE = [1200, 4000];
  const KEEP_DAYS = 60;

  // The date where the user is, not the UTC date: 「2026-12-29」.
  function dateKey(date) {
    return [date.getFullYear(), date.getMonth() + 1, date.getDate()].map((part) => String(part).padStart(2, "0")).join("-");
  }

  function daysBefore(key, count) {
    const [year, month, day] = key.split("-").map(Number);
    return dateKey(new Date(year, month - 1, day - count));
  }

  function slotOf(date) {
    const hour = date.getHours() + date.getMinutes() / 60;
    if (hour >= 4 && hour < 10.5) return "breakfast";
    if (hour >= 10.5 && hour < 15) return "lunch";
    if (hour >= 17 && hour < 21) return "dinner";
    return "snack";
  }

  function goalOf(value) {
    const goal = Math.round(Number(value));
    return goal ? Math.min(GOAL_RANGE[1], Math.max(GOAL_RANGE[0], goal)) : GOAL;
  }

  // A stored value can be broken or from another version: keep what is usable.
  function clean(raw) {
    const log = { goal: goalOf(raw?.goal), days: {} };
    const days = raw && typeof raw.days === "object" && raw.days ? raw.days : {};
    Object.keys(days).filter((key) => /^\d{4}-\d\d-\d\d$/.test(key) && Array.isArray(days[key])).sort().slice(-KEEP_DAYS).forEach((key) => {
      const foods = days[key].filter((food) => food && SLOTS[food.slot] && typeof food.title === "string"
        && KEYS.every((name) => Number.isFinite(food[name]) && food[name] >= 0));
      if (foods.length) log.days[key] = foods;
    });
    return log;
  }

  // items: the rows of ChatEngine.mealCard.
  function add(log, key, slot, items) {
    const rows = items.map(({ id, title, portion_label, count, kcal, protein, fat, carbs }) => ({ slot, id, title, portion_label, count, kcal, protein, fat, carbs }));
    return clean({ ...log, days: { ...log.days, [key]: [...(log.days[key] || []), ...rows] } });
  }

  function remove(log, key, index) {
    return clean({ ...log, days: { ...log.days, [key]: (log.days[key] || []).filter((food, number) => number !== index) } });
  }

  function total(foods) {
    return Object.fromEntries(KEYS.map((name) => [name, Math.round(foods.reduce((sum, food) => sum + food[name], 0) * 10) / 10]));
  }

  function summary(log, key) {
    const foods = (log.days[key] || []).map((food, index) => ({ ...food, index }));
    const sum = total(foods);
    const slots = Object.keys(SLOTS).map((slot) => {
      const own = foods.filter((food) => food.slot === slot);
      return { slot, label: SLOTS[slot], foods: own, kcal: total(own).kcal };
    });
    return { total: sum, left: Math.round(log.goal - sum.kcal), share: sum.kcal / log.goal, slots, count: foods.length };
  }

  function week(log, key) {
    return [6, 5, 4, 3, 2, 1, 0].map((count) => {
      const day = daysBefore(key, count);
      return { day, kcal: total(log.days[day] || []).kcal, known: Boolean(log.days[day]) };
    });
  }

  // The next main meal without food, from the time of the day on: 早餐 is not proposed in the evening.
  function nextSlot(log, key, now) {
    const empty = summary(log, key).slots.filter(({ foods }) => !foods.length).map(({ slot }) => slot);
    const hour = now.getHours();
    const first = hour < 11 ? 0 : hour < 16 ? 1 : hour < 21 ? 2 : 3;
    return MAIN.slice(first).find((slot) => empty.includes(slot)) || null;
  }

  // A main dish for that meal that fits its share of what is left, much protein first. Another one of the best each day.
  function suggest(log, key, now, recipes) {
    const slot = nextSlot(log, key, now);
    if (!slot) return null;
    const { slots, left } = summary(log, key);
    const open = MAIN.slice(MAIN.indexOf(slot)).filter((name) => !slots.find((item) => item.slot === name).foods.length).length;
    const budget = left / open;
    const eaten = new Set((log.days[key] || []).map(({ id }) => id));
    const fits = recipes.filter((recipe) => !eaten.has(recipe.id) && (recipe.tags || []).some((tag) => ["飯", "麵"].includes(tag))
      && recipe.nutrition.kcal >= 200 && recipe.nutrition.kcal <= budget)
      .sort((a, b) => b.nutrition.protein - a.nutrition.protein || a.id.localeCompare(b.id)).slice(0, 7);
    if (!fits.length) return null;
    const recipe = fits[Number(key.slice(-2)) % fits.length];
    return { slot, id: recipe.id, title: recipe.title, kcal: Math.round(recipe.nutrition.kcal) };
  }

  return { SLOTS, GOAL, GOAL_RANGE, dateKey, daysBefore, slotOf, goalOf, clean, add, remove, summary, week, suggest };
})();

if (typeof module !== "undefined") module.exports = DayLog;
