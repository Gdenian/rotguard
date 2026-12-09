enum MasteryState: String, CaseIterable {
    case notStarted
    case studied
    case helped
    case independent
    case verified
}

enum Scheduler {
    static let dailyTaskLimit = 6
    static let backlogDisplayCap = 12
}
