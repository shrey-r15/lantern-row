import SwiftUI

@main
struct LanternRowApp: App {
    @StateObject private var town = Town()
    @Environment(\.scenePhase) private var phase

    var body: some Scene {
        WindowGroup {
            TownView(web: town.web)
                .ignoresSafeArea(edges: Self.edges)
                .background(Color(red: 0.05, green: 0.07, blue: 0.11).ignoresSafeArea())
                .fileImporter(isPresented: $town.picking, allowedContentTypes: [.folder], allowsMultipleSelection: false) { town.picked(try? $0.get().first) } onCancellation: { town.picked(nil) }
                .background(Color.clear.fileExporter(isPresented: $town.saving, document: town.backup, contentTypes: [.json], defaultFilename: town.backup?.name) { town.saved($0) } onCancellation: { town.saved(nil) })
                .persistentSystemOverlays(.hidden)
                #if os(iOS)
                .statusBarHidden()
                #else
                .frame(minWidth: 720, minHeight: 480)
                #endif
                .onChange(of: phase) { if phase == .active { town.cameBack() } }
        }
        #if os(macOS)
        .defaultSize(width: 1280, height: 800)
        #endif
    }

    #if os(iOS)
    private static let edges: Edge.Set = .all
    #else
    private static let edges: Edge.Set = []
    #endif
}
