/// Runs before the site's own code. It gives the site the folder picker that Chrome has, and fits the page round notches.
enum Bridge {
    static let script = #"""
    (() => {
      // Obsidian folders: the same shape as Chrome's directory handles, read through the app
      const url = (id, path) => `/__folder/${id}/${path.map(encodeURIComponent).join('/')}`;
      const file = (id, f) => ({kind: 'file', name: f.path.at(-1), getFile: async () => {
        const load = async () => { const r = await fetch(url(id, f.path)); if (!r.ok) throw Error('missing'); return r };
        if (/\.(md|markdown|txt)$/i.test(f.path.at(-1))) return {name: f.path.at(-1), size: f.size, lastModified: f.at, text: async () => (await load()).text()};
        const b = await (await load()).blob();
        return new File([b], f.path.at(-1), {lastModified: f.at, type: b.type}) }});
      const branch = (id, name, files, depth) => ({kind: 'directory', name, async *values() {
        const inner = new Map();
        for (const f of files) if (f.path.length === depth + 1) yield file(id, f); else { const k = f.path[depth]; inner.has(k) ? inner.get(k).push(f) : inner.set(k, [f]) }
        for (const [k, v] of inner) yield branch(id, k, v, depth + 1) }});
      class Folder {
        constructor({id, name}) { this.appFolder = id; this.name = name; this.kind = 'directory' }
        async queryPermission() { return 'granted' }
        async requestPermission() { return 'granted' }
        async *values() { const r = await fetch(`/__folder/${this.appFolder}`); if (!r.ok) throw Error('missing'); yield* branch(this.appFolder, this.name, await r.json(), 0).values() }
      }
      self.showDirectoryPicker = async () => { try { return new Folder(await webkit.messageHandlers.pickFolder.postMessage(1)) } catch (e) { throw /cancelled/.test(e?.message ?? e) ? new DOMException('cancelled', 'AbortError') : Error('That folder could not be opened.') } };
      Object.defineProperty(self, 'isSecureContext', {get: () => true, configurable: true});
      // a folder comes back from storage as plain data, so give it its methods again
      const get = IDBObjectStore.prototype.get, result = Object.getOwnPropertyDescriptor(IDBRequest.prototype, 'result').get;
      IDBObjectStore.prototype.get = function (...a) { const r = get.apply(this, a); if (this.name === 'dirs') Object.defineProperty(r, 'result', {get() { const v = result.call(r); return v?.appFolder ? new Folder({id: v.appFolder, name: v.name}) : v }}); return r };
      delete Element.prototype.requestPointerLock;      // web views in apps cannot hold the pointer, so looking round is by dragging
      // a Mac beeps at keys a page leaves alone, and W A S D are held down
      addEventListener('keydown', e => { if (e.key.length === 1 && e.key !== ' ' && !e.metaKey && !e.ctrlKey && !/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) e.preventDefault() });
      addEventListener('DOMContentLoaded', () => {
        document.querySelector('meta[name=viewport]').content += ',viewport-fit=cover,maximum-scale=1';
        const s = document.createElement('style');
        s.textContent = `html,body{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}#page,#talk .body,input,textarea{-webkit-user-select:text;user-select:text}
          #top{padding-top:max(14px,env(safe-area-inset-top));padding-left:max(16px,env(safe-area-inset-left));padding-right:max(16px,env(safe-area-inset-right))}
          #foot{padding-bottom:max(16px,env(safe-area-inset-bottom))}
          #sheet{padding:env(safe-area-inset-top) env(safe-area-inset-right) 0 env(safe-area-inset-left)}
          @media(max-width:700px){#talk{padding-bottom:env(safe-area-inset-bottom)}}`;
        document.documentElement.append(s) });      // last, so it comes after the site's own styles
    })();
    """#
}
