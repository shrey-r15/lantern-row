import Foundation

/// Obsidian folders the reader has chosen. The app only ever reads them, and remembers them with security-scoped bookmarks.
enum Folders {
    private static func key(_ id: String) -> String { "folder-" + id }
    #if os(macOS)
    private static let making: URL.BookmarkCreationOptions = [.withSecurityScope, .securityScopeAllowOnlyReadAccess]
    private static let using: URL.BookmarkResolutionOptions = .withSecurityScope
    #else
    private static let making: URL.BookmarkCreationOptions = []
    private static let using: URL.BookmarkResolutionOptions = []
    #endif

    static func remember(_ url: URL) throws -> String {
        let open = url.startAccessingSecurityScopedResource()
        defer { if open { url.stopAccessingSecurityScopedResource() } }
        let id = UUID().uuidString
        UserDefaults.standard.set(try url.bookmarkData(options: making, includingResourceValuesForKeys: nil, relativeTo: nil), forKey: key(id))
        return id
    }

    private static func with<T>(_ id: String, _ work: (URL) throws -> T) throws -> T {
        guard let saved = UserDefaults.standard.data(forKey: key(id)) else { throw CocoaError(.fileNoSuchFile) }
        var stale = false
        let url = try URL(resolvingBookmarkData: saved, options: using, relativeTo: nil, bookmarkDataIsStale: &stale)
        let open = url.startAccessingSecurityScopedResource()
        defer { if open { url.stopAccessingSecurityScopedResource() } }
        if stale, let fresh = try? url.bookmarkData(options: making, includingResourceValuesForKeys: nil, relativeTo: nil) { UserDefaults.standard.set(fresh, forKey: key(id)) }
        return try work(url)
    }

    private struct Item: Encodable { let path: [String]; let size: Int; let at: Int }

    /// Every note and picture inside, as JSON. Hidden folders such as .obsidian are left out.
    static func list(_ id: String) throws -> Data {
        try with(id) { root in
            guard (try? root.checkResourceIsReachable()) == true else { throw CocoaError(.fileNoSuchFile) }
            let wanted: Set<String> = ["md", "markdown", "txt", "png", "jpg", "jpeg", "gif", "webp", "svg"]
            let depth = root.standardizedFileURL.resolvingSymlinksInPath().pathComponents.count, keys: [URLResourceKey] = [.isRegularFileKey, .fileSizeKey, .contentModificationDateKey]
            var items: [Item] = []
            for case let file as URL in FileManager.default.enumerator(at: root, includingPropertiesForKeys: keys, options: [.skipsHiddenFiles, .skipsPackageDescendants]) ?? .init() {
                guard wanted.contains(file.pathExtension.lowercased()), let about = try? file.resourceValues(forKeys: Set(keys)), about.isRegularFile == true else { continue }
                let path = Array(file.standardizedFileURL.resolvingSymlinksInPath().pathComponents.dropFirst(depth))
                items.append(Item(path: path, size: about.fileSize ?? 0, at: Int((about.contentModificationDate ?? .distantPast).timeIntervalSince1970 * 1000)))
            }
            return try JSONEncoder().encode(items)
        }
    }

    /// One file. Coordinated, so a note still in iCloud is downloaded first.
    static func read(_ id: String, _ path: String) throws -> Data {
        try with(id) { root in
            let base = root.standardizedFileURL.resolvingSymlinksInPath(), file = base.appendingPathComponent(path).standardizedFileURL.resolvingSymlinksInPath()
            guard file.path.hasPrefix(base.path + "/") else { throw CocoaError(.fileReadNoPermission) }
            var result: Result<Data, Error> = .failure(CocoaError(.fileReadUnknown)), problem: NSError?
            NSFileCoordinator().coordinate(readingItemAt: file, options: .withoutChanges, error: &problem) { url in result = Result { try Data(contentsOf: url) } }
            if let problem { throw problem }
            return try result.get()
        }
    }
}
