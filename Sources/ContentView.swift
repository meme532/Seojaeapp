import SwiftUI
import WebKit
import UIKit

struct ContentView: UIViewRepresentable {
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
        webView.scrollView.bounces = false
        webView.scrollView.contentInsetAdjustmentBehavior = .never
        webView.isOpaque = false
        let bg = UIColor(red: 246/255.0, green: 243/255.0, blue: 237/255.0, alpha: 1.0)
        webView.backgroundColor = bg
        webView.scrollView.backgroundColor = bg

        if let indexURL = Bundle.main.url(forResource: "index", withExtension: "html", subdirectory: "web") {
            let webDir = indexURL.deletingLastPathComponent()
            webView.loadFileURL(indexURL, allowingReadAccessTo: webDir)
        }
        return webView
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}
}

final class SeojaeBridge: NSObject, WKScriptMessageHandler {
    weak var webView: WKWebView?

    private var documentsDir: URL? {
        FileManager.default.urls(for: .documentDirectory, in: .userDomainMask).first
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
