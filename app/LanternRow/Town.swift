import SwiftUI
import UniformTypeIdentifiers
import WebKit

/// The backup file the site makes.
struct Backup: FileDocument {
    static let readableContentTypes = [UTType.json]
    var name = "Lantern Row.json"
    var data = Data()
    init(name: String, data: Data) { self.name = name; self.data = data }
    init(configuration: ReadConfiguration) throws { data = configuration.file.regularFileContents ?? Data() }
    func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper { FileWrapper(regularFileWithContents: data) }
}

/// The web view that shows the town, and what the site needs from the device.
final class Town: NSObject, ObservableObject, WKUIDelegate, WKNavigationDelegate, WKScriptMessageHandlerWithReply {
    @Published var picking = false
    @Published var saving = false
    private(set) var backup: Backup?
    private var answer: ((Any?, String?) -> Void)?
    private static let home = URL(string: "\(SiteFiles.scheme)://town/index.html")!

    lazy var web: WKWebView = {
        let setup = WKWebViewConfiguration()
        setup.setURLSchemeHandler(SiteFiles(), forURLScheme: SiteFiles.scheme)
        setup.userContentController.addUserScript(WKUserScript(source: Bridge.script, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        setup.userContentController.addScriptMessageHandler(self, contentWorld: .page, name: "pickFolder")
        setup.userContentController.addScriptMessageHandler(self, contentWorld: .page, name: "saveFile")
        #if os(iOS)
        setup.allowsInlineMediaPlayback = true
        #endif
        let web = WKWebView(frame: .zero, configuration: setup)
        web.uiDelegate = self
        web.navigationDelegate = self
        #if os(iOS)
        web.isOpaque = false
        web.backgroundColor = .clear
        web.scrollView.isScrollEnabled = false
        web.scrollView.contentInsetAdjustmentBehavior = .never
        #endif
        #if DEBUG
        web.isInspectable = true
        #endif
        web.load(URLRequest(url: Self.home))
        return web
    }()

    /// The site rereads linked Obsidian folders whenever its window gets the focus.
    func cameBack() { web.evaluateJavaScript("dispatchEvent(new Event('focus'))") }

    // MARK: Choosing an Obsidian folder, and saving a backup

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage, replyHandler: @escaping (Any?, String?) -> Void) {
        answer?(nil, "cancelled")
        answer = replyHandler
        if message.name == "saveFile" {
            guard let file = message.body as? [String: String], let name = file["name"], let text = file["text"] else { answer = nil; replyHandler(nil, "failed"); return }
            backup = Backup(name: name, data: Data(text.utf8))
            saving = true
        } else { picking = true }
    }

    func saved(_ how: Result<URL, Error>?) {
        switch how {
        case .success: answer?(true, nil)
        case .failure: answer?(nil, "failed")
        case nil: answer?(nil, "cancelled")
        }
        answer = nil
        backup = nil
    }

    func picked(_ url: URL?) {
        defer { answer = nil }
        guard let url else { answer?(nil, "cancelled"); return }
        do { answer?(["id": try Folders.remember(url), "name": url.lastPathComponent], nil) } catch { answer?(nil, "failed") }
    }

    // MARK: Links and page loads

    func webView(_ web: WKWebView, createWebViewWith setup: WKWebViewConfiguration, for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        open(action.request.url)
        return nil
    }

    func webView(_ web: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        let url = action.request.url
        if url?.scheme == SiteFiles.scheme || url?.scheme == "about" || url?.scheme == "blob" { decisionHandler(.allow); return }
        decisionHandler(.cancel)
        if action.navigationType == .linkActivated { open(url) }
    }

    /// If the system closes the page to free memory, start it again.
    func webViewWebContentProcessDidTerminate(_ web: WKWebView) { web.load(URLRequest(url: Self.home)) }

    private func open(_ url: URL?) {
        guard let url, ["https", "http", "mailto"].contains(url.scheme) else { return }
        #if os(macOS)
        NSWorkspace.shared.open(url)
        #else
        UIApplication.shared.open(url)
        #endif
    }

    #if os(macOS)
    /// Mac web views need the app to show the panel for "Choose a file" buttons.
    func webView(_ web: WKWebView, runOpenPanelWith wants: WKOpenPanelParameters, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping ([URL]?) -> Void) {
        let panel = NSOpenPanel()
        panel.allowsMultipleSelection = wants.allowsMultipleSelection
        panel.canChooseDirectories = wants.allowsDirectories
        panel.canChooseFiles = !wants.allowsDirectories
        panel.begin { completionHandler($0 == .OK ? panel.urls : nil) }
    }
    #endif
}

#if os(macOS)
struct TownView: NSViewRepresentable {
    let web: WKWebView
    func makeNSView(context: Context) -> WKWebView {
        DispatchQueue.main.async { web.window?.makeFirstResponder(web) }
        return web
    }
    func updateNSView(_ view: WKWebView, context: Context) {}
}
#else
struct TownView: UIViewRepresentable {
    let web: WKWebView
    func makeUIView(context: Context) -> WKWebView { web }
    func updateUIView(_ view: WKWebView, context: Context) {}
}
#endif
