// SPDX-License-Identifier: GPL-2.0-or-later
import Foundation

/// How long each game has been played from Husk, kept on this iPhone: a session starts when its screen appears and is
/// counted when it goes.
@MainActor enum Playtime {
    private static let key = "husk.playtime"
    private static var started: [String: Date] = [:]

    static var all: [String: Double] { UserDefaults.standard.dictionary(forKey: key) as? [String: Double] ?? [:] }
    static func seconds(_ id: String) -> Double { all[id] ?? 0 }

    static func begin(_ id: String) { started[id] = Date() }
    static func end(_ id: String) {
        guard let s = started.removeValue(forKey: id) else { return }
        let add = Date().timeIntervalSince(s)
        guard add > 2, add < 24 * 3600 else { return }
        var d = all
        d[id, default: 0] += add
        UserDefaults.standard.set(d, forKey: key)
    }

    /// "3h 42m", "12m", "0m".
    static func text(_ seconds: Double) -> String {
        let m = Int(seconds / 60), h = m / 60
        return h > 0 ? "\(h)h \(m % 60)m" : "\(m)m"
    }
}

extension LibraryItem {
    /// What the website's game links name it by: the Android package, or a PS4 game's title ID.
    var accountID: String? {
        if case .ps4(let g) = self { return g.titleID }
        return packageName
    }
}
