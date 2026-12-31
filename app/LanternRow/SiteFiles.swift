import ImageIO
import UniformTypeIdentifiers
import WebKit

/// Serves the site from inside the app, and linked Obsidian folders under /__folder/<id>/. Everything is read-only.
final class SiteFiles: NSObject, WKURLSchemeHandler {
    static let scheme = "lantern"
    private let queue = DispatchQueue(label: "site-files", qos: .userInitiated, attributes: .concurrent)
    private var live = Set<ObjectIdentifier>()      // main thread only
    private let root = Bundle.main.resourceURL!.standardizedFileURL
    /// Devices with little memory get half-size surface pictures, so the town fits.
    private let small: Bool = {
        #if os(iOS)
        return ProcessInfo.processInfo.physicalMemory < 7_000_000_000
        #else
        return false
        #endif
    }()

    func webView(_ web: WKWebView, start task: WKURLSchemeTask) {
        let id = ObjectIdentifier(task), url = task.request.url!
        live.insert(id)
        queue.async { [self] in
            let found = try? load(url)
            DispatchQueue.main.async { [self] in
                guard live.remove(id) != nil else { return }
                let head = ["Content-Type": found?.type ?? "text/plain", "Content-Length": "\(found?.data.count ?? 0)", "Cache-Control": "no-cache"]
                task.didReceive(HTTPURLResponse(url: url, statusCode: found == nil ? 404 : 200, httpVersion: "HTTP/1.1", headerFields: head)!)
                task.didReceive(found?.data ?? Data())
                task.didFinish()
            }
        }
    }

    func webView(_ web: WKWebView, stop task: WKURLSchemeTask) { live.remove(ObjectIdentifier(task)) }

    private func load(_ url: URL) throws -> (data: Data, type: String) {
        let path = url.path
        if path.hasPrefix("/__folder/") {
            let bits = path.dropFirst("/__folder/".count).split(separator: "/", maxSplits: 1).map(String.init)
            guard let id = bits.first else { throw CocoaError(.fileNoSuchFile) }
            if bits.count == 1 { return (try Folders.list(id), "application/json") }
            return (try Folders.read(id, bits[1]), Self.type(bits[1]))
        }
        let file = root.appendingPathComponent(path == "/" ? "index.html" : path).standardizedFileURL
        guard file.path.hasPrefix(root.path + "/") else { throw CocoaError(.fileReadNoPermission) }
        if small, path.hasPrefix("/world/tex/"), path.hasSuffix(".jpg") || path.hasSuffix(".webp"), let data = Self.half(file) { return (data, "image/jpeg") }
        return (try Data(contentsOf: file, options: .mappedIfSafe), Self.type(path))
    }

    private static func type(_ path: String) -> String {
        switch (path as NSString).pathExtension.lowercased() {
        case "js": return "text/javascript"
        case "html": return "text/html; charset=utf-8"
        case "md", "markdown", "txt": return "text/plain; charset=utf-8"
        case "gz": return "application/octet-stream"
        case let end: return UTType(filenameExtension: end)?.preferredMIMEType ?? "application/octet-stream"
        }
    }

    private static func half(_ file: URL) -> Data? {
        let want = [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceThumbnailMaxPixelSize: 512] as CFDictionary
        guard let source = CGImageSourceCreateWithURL(file as CFURL, nil), let image = CGImageSourceCreateThumbnailAtIndex(source, 0, want) else { return nil }
        let data = NSMutableData()
        guard let out = CGImageDestinationCreateWithData(data, UTType.jpeg.identifier as CFString, 1, nil) else { return nil }
        CGImageDestinationAddImage(out, image, [kCGImageDestinationLossyCompressionQuality: 0.88] as CFDictionary)
        return CGImageDestinationFinalize(out) ? data as Data : nil
    }
}
