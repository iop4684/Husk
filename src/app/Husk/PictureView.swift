// SPDX-License-Identifier: GPL-2.0-or-later
import SwiftUI

/// A picture from disk, decoded off the main thread at the size it is drawn.
struct PictureView: View {
    let path: String
    let pixels: Int
    var fill = true
    @State private var image: UIImage?

    var body: some View {
        ZStack {
            Color(uiColor: .secondarySystemBackground)
            if let image {
                Image(uiImage: image).resizable().aspectRatio(contentMode: fill ? .fill : .fit).transition(.opacity)
            }
        }
        .task(id: path) {
            if let hit = IconCache.shared.cached(path, pixels: pixels) { image = hit; return }
            let loaded = await IconCache.shared.load(path, pixels: pixels)
            withAnimation(.easeOut(duration: 0.2)) { image = loaded }
        }
    }
}
