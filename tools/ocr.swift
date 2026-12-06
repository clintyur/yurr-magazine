// Reads text from slide images with Apple's Vision framework.
// Usage: swift tools/ocr.swift img1.jpg img2.png ...  -> one JSON object per line on stdout
import Foundation
import Vision
import AppKit

for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("{\"path\": \(String(reflecting: path)), \"error\": \"unreadable\"}"); continue
    }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = true
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    var lines: [[String: Any]] = []
    for obs in (req.results ?? []) {
        guard let top = obs.topCandidates(1).first else { continue }
        let b = obs.boundingBox  // normalized, origin bottom-left
        lines.append(["t": top.string, "x": b.minX, "y": 1 - b.maxY, "w": b.width, "h": b.height])
    }
    let obj: [String: Any] = ["path": path, "w": cg.width, "h": cg.height, "lines": lines]
    let data = try! JSONSerialization.data(withJSONObject: obj)
    print(String(data: data, encoding: .utf8)!)
}
