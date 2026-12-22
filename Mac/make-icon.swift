// Makes the Mac icon from the iPhone's (the same mark, untouched): the full square clipped to the Mac's rounded shape on
// its transparent canvas (Apple's grid: 824 of 1024 points, corner 185.4), in every size the App Store asks for.
//   swift Mac/make-icon.swift InternationalCall/Assets.xcassets/AppIcon.appiconset/icon-1024.png Mac/Assets.xcassets/AppIcon.appiconset
import AppKit

let source = NSImage(contentsOfFile: CommandLine.arguments[1])!.cgImage(forProposedRect: nil, context: nil, hints: nil)!
let folder = URL(fileURLWithPath: CommandLine.arguments[2])
var images: [[String: String]] = []
for (points, scale) in [(16, 1), (16, 2), (32, 1), (32, 2), (128, 1), (128, 2), (256, 1), (256, 2), (512, 1), (512, 2)] {
    let pixels = points * scale, k = CGFloat(pixels) / 1024
    let context = CGContext(data: nil, width: pixels, height: pixels, bitsPerComponent: 8, bytesPerRow: 0,
                            space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    context.interpolationQuality = .high
    let body = CGRect(x: 100 * k, y: 100 * k, width: 824 * k, height: 824 * k)
    let shape = CGPath(roundedRect: body, cornerWidth: 185.4 * k, cornerHeight: 185.4 * k, transform: nil)
    context.saveGState()
    context.setShadow(offset: CGSize(width: 0, height: -10 * k), blur: 20 * k, color: CGColor(gray: 0, alpha: 0.3))
    context.addPath(shape); context.setFillColor(CGColor(gray: 1, alpha: 1)); context.fillPath()
    context.restoreGState()
    context.addPath(shape); context.clip()
    context.draw(source, in: body)
    let name = "icon-\(points)@\(scale)x.png"
    try NSBitmapImageRep(cgImage: context.makeImage()!).representation(using: .png, properties: [:])!.write(to: folder.appendingPathComponent(name))
    images.append(["filename": name, "idiom": "mac", "scale": "\(scale)x", "size": "\(points)x\(points)"])
}
let contents: [String: Any] = ["images": images, "info": ["author": "xcode", "version": 1]]
try JSONSerialization.data(withJSONObject: contents, options: [.prettyPrinted, .sortedKeys]).write(to: folder.appendingPathComponent("Contents.json"))
