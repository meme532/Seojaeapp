import SwiftUI
import WebKit
import UIKit
import CryptoKit

struct ContentView: View {
    var body: some View {
        ZStack {
            Color(red: 246/255.0, green: 243/255.0, blue: 237/255.0)
                .ignoresSafeArea()
            SeojaeWebView()
                .ignoresSafeArea(.keyboard, edges: .bottom)
        }
    }
}

struct SeojaeWebView: UIViewRepresentable {
    func makeCoordinator() -> SeojaeBridge {
        SeojaeBridge()
    }

    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.allowsInlineMediaPlayback = true
        config.preferences.javaScriptCanOpenWindowsAutomatically = true

        let controller = WKUserContentController()
        controller.add(context.coordinator, name: "seojaeNative")
        config.userContentController = controller

        let webView = WKWebView(frame: .zero, configuration: config)
        context.coordinator.webView = webView
        webView.navigationDelegate = context.coordinator
        webView.scrollView.delegate = context.coordinator
        webView.scrollView.bounces = false
        webView.scrollView.isScrollEnabled = false
        webView.scrollView.contentInsetAdjustmentBehavior = .never
        webView.isOpaque = false
        let bg = UIColor(red: 246/255.0, green: 243/255.0, blue: 237/255.0, alpha: 1.0)
        webView.backgroundColor = bg
        webView.scrollView.backgroundColor = bg

        context.coordinator.loadInitialWebView()
        context.coordinator.startObservers()
        context.coordinator.checkForWebUpdate()
        return webView
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}
}

final class SeojaeBridge: NSObject, WKScriptMessageHandler, WKNavigationDelegate, UIScrollViewDelegate {
    func scrollViewDidScroll(_ scrollView: UIScrollView) {
        if scrollView.contentOffset != .zero {
            scrollView.contentOffset = .zero
        }
    }

    weak var webView: WKWebView?
    private let remoteURLCandidates = [
        "https://raw.githubusercontent.com/meme532/Seojaeapp/main/web/index.html",
        "https://meme532.github.io/Seojaeapp/index.html"
    ]
    private var isCheckingUpdate = false
    private var isPageLoaded = false
    private var pendingUpdateBanner = false
    private var observers: [NSObjectProtocol] = []

    deinit {
        observers.forEach { NotificationCenter.default.removeObserver($0) }
    }

    private var documentsDir: URL? {
        FileManager.default.urls(for: .documentDirectory, in: .userDomainMask).first
    }

    private var cachedWebDir: URL? {
        guard let appSupport = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask).first else {
            return nil
        }
        let dir = appSupport.appendingPathComponent("seojae_web", isDirectory: true)
        if !FileManager.default.fileExists(atPath: dir.path) {
            try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        }
        return dir
    }

    private var cachedIndexURL: URL? {
        cachedWebDir?.appendingPathComponent("index.html")
    }

    private var bundledIndexURL: URL? {
        Bundle.main.url(forResource: "index", withExtension: "html", subdirectory: "web")
    }

    private func activeIndexURL() -> URL? {
        if let cached = cachedIndexURL,
           FileManager.default.fileExists(atPath: cached.path),
           let attrs = try? FileManager.default.attributesOfItem(atPath: cached.path),
           let size = attrs[.size] as? Int, size > 10000 {
            return cached
        }
        return bundledIndexURL
    }

    func loadInitialWebView() {
        guard let webView = webView, let targetURL = activeIndexURL() else { return }
        isPageLoaded = false
        pendingUpdateBanner = false
        let readAccessDir = targetURL.deletingLastPathComponent()
        webView.loadFileURL(targetURL, allowingReadAccessTo: readAccessDir)
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        isPageLoaded = true
        if pendingUpdateBanner {
            showUpdateBanner()
        }
    }

    func startObservers() {
        let nc = NotificationCenter.default

        observers.append(nc.addObserver(
            forName: UIApplication.willEnterForegroundNotification,
            object: nil,
            queue: .main
        ) { [weak self] _ in
            self?.checkForWebUpdate()
        })

        // Slide statusbar (글자 수 바) GPU-composited right on top of keyboard at 120fps with native duration & curve!
        observers.append(nc.addObserver(
            forName: UIResponder.keyboardWillChangeFrameNotification,
            object: nil,
            queue: .main
        ) { [weak self] note in
            guard let self = self,
                  let webView = self.webView,
                  let info = note.userInfo,
                  let endFrame = info[UIResponder.keyboardFrameEndUserInfoKey] as? CGRect else { return }
            let duration = (info[UIResponder.keyboardAnimationDurationUserInfoKey] as? Double) ?? 0.25
            let frameInWeb = webView.convert(endFrame, from: nil)
            let rawOverlap = max(0, webView.bounds.maxY - frameInWeb.minY)
            let safeBottom = webView.safeAreaInsets.bottom
            let offset = max(0, Int(rawOverlap - safeBottom))
            let js = "if (window.__seojaeSetKeyboard) { window.__seojaeSetKeyboard(" + String(offset) + ", " + String(format: "%.3f", duration) + "); }"
            webView.evaluateJavaScript(js, completionHandler: nil)
        })

        observers.append(nc.addObserver(
            forName: UIResponder.keyboardWillHideNotification,
            object: nil,
            queue: .main
        ) { [weak self] note in
            guard let webView = self?.webView else { return }
            let duration = (note.userInfo?[UIResponder.keyboardAnimationDurationUserInfoKey] as? Double) ?? 0.25
            let js = "if (window.__seojaeSetKeyboard) { window.__seojaeSetKeyboard(0, " + String(format: "%.3f", duration) + "); }"
            webView.evaluateJavaScript(js, completionHandler: nil)
        })
    }

    private func sha256Hex(_ data: Data) -> String {
        SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
    }

    func checkForWebUpdate() {
        guard !isCheckingUpdate, cachedIndexURL != nil else { return }
        isCheckingUpdate = true
        tryFetchCandidate(index: 0)
    }

    private func tryFetchCandidate(index: Int) {
        guard index < remoteURLCandidates.count,
              let cachedURL = cachedIndexURL,
              let remoteBase = URL(string: remoteURLCandidates[index]) else {
            isCheckingUpdate = false
            return
        }

        var components = URLComponents(url: remoteBase, resolvingAgainstBaseURL: false)
        components?.queryItems = [URLQueryItem(name: "t", value: String(Int(Date().timeIntervalSince1970)))]
        guard let requestURL = components?.url else {
            tryFetchCandidate(index: index + 1)
            return
        }

        var request = URLRequest(url: requestURL)
        request.cachePolicy = .reloadIgnoringLocalAndRemoteCacheData
        request.timeoutInterval = 10

        URLSession.shared.dataTask(with: request) { [weak self] data, response, error in
            guard let self = self else { return }
            guard error == nil,
                  let http = response as? HTTPURLResponse,
                  http.statusCode == 200,
                  let data = data,
                  data.count > 10000,
                  let text = String(data: data, encoding: .utf8),
                  text.contains("seojae_library_v2") else {
                self.tryFetchCandidate(index: index + 1)
                return
            }

            defer { self.isCheckingUpdate = false }

            let newHash = self.sha256Hex(data)
            let currentURL = self.activeIndexURL()
            let currentData = currentURL.flatMap { try? Data(contentsOf: $0) }
            let currentHash = currentData.map { self.sha256Hex($0) }

            if currentHash == newHash {
                return
            }

            do {
                try data.write(to: cachedURL, options: .atomic)
                DispatchQueue.main.async { [weak self] in
                    guard let self = self else { return }
                    self.pendingUpdateBanner = true
                    if self.isPageLoaded {
                        self.showUpdateBanner()
                    }
                }
            } catch {
                // Keep running offline with current copy
            }
        }.resume()
    }

    private func showUpdateBanner() {
        guard let webView = webView else { return }
        let js = """
        (function() {
          if (!document.body || document.getElementById('seojae-ota-banner')) return;
          var bar = document.createElement('div');
          bar.id = 'seojae-ota-banner';
          bar.style.cssText = 'position:fixed;left:50%;bottom:calc(18px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:99999;background:#2b211a;color:#f6f2ea;padding:10px 14px;border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,0.28);display:flex;align-items:center;gap:12px;font-family:-apple-system,BlinkMacSystemFont,sans-serif;font-size:13px;max-width:92vw;';
          var msg = document.createElement('span');
          msg.textContent = '새 버전이 다운로드되었습니다.';
          var btn = document.createElement('button');
          btn.textContent = '지금 적용';
          btn.style.cssText = 'background:#c89f65;color:#1f1712;border:none;border-radius:8px;padding:6px 10px;font-weight:700;font-size:12px;cursor:pointer;white-space:nowrap;';
          btn.onclick = function() {
            if (window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.seojaeNative) {
              window.webkit.messageHandlers.seojaeNative.postMessage({ action: 'reloadLatest' });
            } else {
              location.reload();
            }
          };
          var close = document.createElement('button');
          close.textContent = '✕';
          close.style.cssText = 'background:transparent;color:#d6cdc2;border:none;font-size:14px;cursor:pointer;padding:2px 4px;';
          close.onclick = function() { bar.remove(); };
          bar.appendChild(msg);
          bar.appendChild(btn);
          bar.appendChild(close);
          document.body.appendChild(bar);
        })();
        """
        webView.evaluateJavaScript(js, completionHandler: nil)
    }

    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any],
              let action = body["action"] as? String else { return }

        switch action {
        case "saveFile":
            guard let relPath = body["path"] as? String,
                  let dataStr = body["data"] as? String,
                  let docs = documentsDir else { return }
            let cleanName = (relPath as NSString).lastPathComponent
            let fileURL = docs.appendingPathComponent(cleanName)
            try? dataStr.write(to: fileURL, atomically: true, encoding: .utf8)

        case "loadFile":
            guard let relPath = body["path"] as? String,
                  let callback = body["callback"] as? String,
                  let docs = documentsDir else { return }
            let cleanName = (relPath as NSString).lastPathComponent
            let fileURL = docs.appendingPathComponent(cleanName)
            let payload: [String: Any]
            if let text = try? String(contentsOf: fileURL, encoding: .utf8) {
                payload = ["ok": true, "data": text]
            } else {
                payload = ["ok": false]
            }
            guard let jsonData = try? JSONSerialization.data(withJSONObject: payload),
                  let jsonStr = String(data: jsonData, encoding: .utf8) else { return }
            DispatchQueue.main.async { [weak self] in
                self?.webView?.evaluateJavaScript("if (window.\(callback)) { window.\(callback)(\(jsonStr)); }", completionHandler: nil)
            }

        case "reloadLatest":
            DispatchQueue.main.async { [weak self] in
                self?.loadInitialWebView()
            }

        case "checkUpdate":
            checkForWebUpdate()

        case "print":
            DispatchQueue.main.async { [weak self] in
                self?.presentPrintSheet()
            }

        default:
            break
        }
    }

    private func presentPrintSheet() {
        guard let webView = webView else { return }
        let printInfo = UIPrintInfo(dictionary: nil)
        printInfo.outputType = .general
        printInfo.jobName = "서재 원고 PDF"

        let printController = UIPrintInteractionController.shared
        printController.printInfo = printInfo
        printController.printFormatter = webView.viewPrintFormatter()

        if UIDevice.current.userInterfaceIdiom == .pad {
            let rect = CGRect(x: webView.bounds.midX, y: webView.bounds.midY, width: 1, height: 1)
            printController.present(from: rect, in: webView, animated: true, completionHandler: nil)
        } else {
            printController.present(animated: true, completionHandler: nil)
        }
    }
}
