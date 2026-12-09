struct DailyPlanViewModel {
    func visibleDueCount(totalDue: Int) -> Int {
        min(totalDue, Scheduler.dailyTaskLimit)
    }

    func backlogBadgeCount(totalBacklog: Int) -> Int {
        min(totalBacklog, Scheduler.backlogDisplayCap)
    }

    func initialState() -> MasteryState {
        .notStarted
    }
}
