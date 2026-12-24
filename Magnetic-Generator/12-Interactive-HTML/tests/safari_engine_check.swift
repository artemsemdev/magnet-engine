// Opens the page from file:// in WebKit, the engine of Safari, at desktop and phone width, and clicks through it.
// Run from the project folder:
//   swiftc -O 12-Interactive-HTML/tests/safari_engine_check.swift -o "$TMPDIR/wk" && "$TMPDIR/wk" 12-Interactive-HTML 1440 && "$TMPDIR/wk" 12-Interactive-HTML 390
import Cocoa
import WebKit

let folder = URL(fileURLWithPath: CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : ".").standardizedFileURL
let wide = CommandLine.arguments.count > 2 ? Int(CommandLine.arguments[2])! : 1440, tall = wide < 500 ? 844 : 900
let page = folder.appendingPathComponent("Magnetic-Generator.html"), shots = folder.appendingPathComponent("tests/screenshots")

let trap = """
window.__err = []; window.addEventListener('error', e => __err.push(String(e.message || (e.target && e.target.src) || e)), true);
window.addEventListener('unhandledrejection', e => __err.push('promise: ' + e.reason));
for (const k of ['error', 'warn']) { const f = console[k]; console[k] = (...a) => { __err.push(k + ': ' + a.join(' ')); f.apply(console, a); }; }
"""
let script = """
const wait = ms => new Promise(r => setTimeout(r, ms)), t0 = performance.now(), out = {};
while (!document.documentElement.dataset.ready && performance.now() - t0 < 20000) await wait(50);
out.ready = !!document.documentElement.dataset.ready; if (!out.ready) return JSON.stringify(Object.assign(out, { errors: __err }));
const M = window.MG40; out.webgl = !!M.SV && !!M.V; out.sections = document.querySelectorAll('main > section').length; document.documentElement.style.scrollBehavior = 'auto';
const X = { ...M.X, modules: 4, gens: 1, drop: 11, water: M.D.op[M.D.op.length - 1].water_l_s, kwh: 3500 }; out.kwh_with_generator = Math.round(M.yearly(X, M.D.year).kwh); document.querySelectorAll('details').forEach(d => d.open = true);
let clicked = 0; for (const b of document.querySelectorAll('button')) { if (b.disabled || !b.offsetParent ) continue; b.click(); clicked++; if (clicked % 12 === 0) await wait(30); }
for (const s of document.querySelectorAll('input[type=range]')) for (const v of [s.min, s.max, s.defaultValue]) { s.value = v; s.dispatchEvent(new Event('input', { bubbles: true })); s.dispatchEvent(new Event('change', { bubbles: true })); await wait(5); }
out.buttons_clicked = clicked; out.sliders_moved = document.querySelectorAll('input[type=range]').length; await wait(800);
document.getElementById('system').scrollIntoView(); Object.assign(M.S, { sun: false, water: true, cut: false, level: 100, need: 0 }); M.draw(); await wait(300); const a = M.SV.pivot.rotation.y; await wait(600); out.wheel_stops_when_full = M.SV.pivot.rotation.y === a;
Object.assign(M.S, { sun: true, water: true, cut: false, level: 60, need: 400 }); M.draw(); await wait(900); out.wheel_turns_with_water = M.SV.pivot.rotation.y !== a; document.querySelector('#sys-views button').click(); await wait(900);
out.overflow_px = document.documentElement.scrollWidth - innerWidth;
out.requests = performance.getEntriesByType('resource').map(e => e.name).filter(n => !/^(data|blob):/.test(n)).map(n => n.slice(0, 120));
let n = 0; const f0 = performance.now(); await new Promise(r => { const f = () => { n++; performance.now() - f0 < 2000 ? requestAnimationFrame(f) : r(); }; requestAnimationFrame(f); }); out.fps = Math.round(n / (performance.now() - f0) * 1000);
out.errors = __err; out.agent = navigator.userAgent; return JSON.stringify(out);
"""

final class Check: NSObject, WKNavigationDelegate {
    let view: WKWebView, window: NSWindow
    override init() {
        let c = WKWebViewConfiguration()
        c.userContentController.addUserScript(WKUserScript(source: trap, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        let r = NSRect(x: 0, y: 0, width: wide, height: tall)
        view = WKWebView(frame: r, configuration: c)
        window = NSWindow(contentRect: r, styleMask: [.titled], backing: .buffered, defer: false)
        super.init()
        window.contentView = view; window.title = "Safari engine check"; window.orderFront(nil); view.navigationDelegate = self
        view.loadFileURL(page, allowingReadAccessTo: folder)
    }
    func finish(_ d: [String: Any], _ code: Int32) {
        let j = try! JSONSerialization.data(withJSONObject: d, options: [.prettyPrinted, .sortedKeys, .withoutEscapingSlashes])
        try? j.write(to: folder.appendingPathComponent("tests/safari_engine_check_result_\(wide).json")); print(String(data: j, encoding: .utf8)!); exit(code)
    }
    func webView(_ w: WKWebView, didFail n: WKNavigation!, withError e: Error) { finish(["failure": e.localizedDescription], 1) }
    func webView(_ w: WKWebView, didFailProvisionalNavigation n: WKNavigation!, withError e: Error) { finish(["failure": e.localizedDescription], 1) }
    func webViewWebContentProcessDidTerminate(_ w: WKWebView) { finish(["failure": "the web process ended"], 1) }
    func webView(_ w: WKWebView, didFinish n: WKNavigation!) {
        w.callAsyncJavaScript(script, arguments: [:], in: nil, in: .page) { r in
            guard case .success(let v) = r, let s = v as? String, var d = try? JSONSerialization.jsonObject(with: Data(s.utf8)) as? [String: Any] else { self.finish(["failure": "\(r)"], 1); return }
            let good = d["ready"] as? Bool == true && (d["errors"] as? [Any])?.isEmpty == true && (d["requests"] as? [Any])?.isEmpty == true && (d["overflow_px"] as? Int ?? 1) <= 0 && d["webgl"] as? Bool == true && d["wheel_stops_when_full"] as? Bool == true && d["wheel_turns_with_water"] as? Bool == true
            d["passed"] = good
            w.takeSnapshot(with: nil) { image, _ in
                if let t = image?.tiffRepresentation, let p = NSBitmapImageRep(data: t)?.representation(using: .png, properties: [:]) { try? p.write(to: shots.appendingPathComponent("webkit-\(wide)-system.png")) }
                self.finish(d, good ? 0 : 1)
            }
        }
    }
}
let app = NSApplication.shared
app.setActivationPolicy(.accessory)
let check = Check()
DispatchQueue.main.asyncAfter(deadline: .now() + 60) { check.finish(["failure": "no answer after 60 s"], 1) }
app.run()
