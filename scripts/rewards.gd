class_name Rewards

const ACHIEVEMENTS := [
	{"id": "sower", "title": "Sower: sow 100 seeds", "stat": "plant", "count": 100, "coins": 150},
	{"id": "reaper", "title": "Reaper: harvest 50 crops", "stat": "harvest", "count": 50, "coins": 150},
	{"id": "granary", "title": "Granary: harvest 500 crops", "stat": "harvest", "count": 500, "coins": 1000},
	{"id": "trader", "title": "Trader: sell 200 goods", "stat": "sell", "count": 200, "coins": 400},
	{"id": "builder", "title": "Builder: build 10 things", "stat": "build", "count": 10, "coins": 300},
	{"id": "keeper", "title": "Keeper: buy 6 animals", "stat": "animal", "count": 6, "coins": 300},
	{"id": "gatherer", "title": "Gatherer: collect 50 animal goods", "stat": "collect", "count": 50, "coins": 500},
	{"id": "artisan", "title": "Artisan: make 30 goods", "stat": "make", "count": 30, "coins": 600},
	{"id": "veteran", "title": "Veteran: reach level 8", "stat": "level", "count": 8, "coins": 800, "gems": 3},
	{"id": "merchant", "title": "Merchant: fill 20 orders", "stat": "order", "count": 20, "coins": 800, "gems": 2},
	{"id": "orchardist", "title": "Orchardist: pick 60 fruit", "stat": "pick", "count": 60, "coins": 600, "gems": 1},
	{"id": "angler", "title": "Angler: catch 40 fish", "stat": "fish", "count": 40, "coins": 500, "gems": 1},
	{"id": "grower", "title": "Grower: fertilize 30 crops", "stat": "fertilize", "count": 30, "coins": 400, "gems": 1},
	{"id": "master", "title": "Master farmer: reach level 12", "stat": "level", "count": 12, "coins": 2500, "gems": 5},
]
const DAILY_BASE := 50
const DAILY_STEP := 25
const STREAK_CAP := 7


static func progress(award: Dictionary) -> int:
	var done := Progress.level() if award["stat"] == "level" else int(SaveManager.data["stats"].get(award["stat"], 0))
	return mini(done, award["count"])


static func is_claimed(award: Dictionary) -> bool:
	return SaveManager.data["awards"].has(award["id"])


static func can_claim(award: Dictionary) -> bool:
	return not is_claimed(award) and progress(award) >= award["count"]


static func claim(award: Dictionary) -> bool:
	if not can_claim(award):
		return false
	SaveManager.data["awards"].append(award["id"])
	SaveManager.add_coins(award["coins"])
	SaveManager.data["gems"] = int(SaveManager.data["gems"]) + award.get("gems", 0)
	SaveManager.save_game()
	return true


# Calendar day in the player's time zone
static func today() -> int:
	var bias: int = Time.get_time_zone_from_system()["bias"]
	return floori((Farm.now() + bias * 60) / 86400.0)


static func can_claim_daily() -> bool:
	return today() > int(SaveManager.data["daily"].get("day", 0))


static func next_streak() -> int:
	var daily: Dictionary = SaveManager.data["daily"]
	var kept: bool = today() - int(daily.get("day", 0)) == 1
	return mini(int(daily.get("streak", 0)) + 1, STREAK_CAP) if kept else 1


static func daily_coins() -> int:
	return DAILY_BASE + DAILY_STEP * (next_streak() - 1)


static func claim_daily() -> int:
	if not can_claim_daily():
		return 0
	var coins := daily_coins()
	SaveManager.data["daily"] = {"day": today(), "streak": next_streak()}
	SaveManager.add_coins(coins)
	SaveManager.save_game()
	return coins
