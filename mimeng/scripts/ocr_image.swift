import Foundation
import Vision

if CommandLine.arguments.count < 2 {
    FileHandle.standardError.write(Data("Usage: ocr_image image_path...\n".utf8))
    exit(2)
}

for path in CommandLine.arguments.dropFirst() {
    let url = URL(fileURLWithPath: path)
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.recognitionLanguages = ["zh-Hans", "en-US"]
    request.usesLanguageCorrection = true

    let handler = VNImageRequestHandler(url: url, options: [:])
    do {
        try handler.perform([request])
        let lines = (request.results ?? []).compactMap { observation in
            observation.topCandidates(1).first?.string
        }
        print("<<<OCR_FILE \(path)>>>")
        print(lines.joined(separator: "\n"))
    } catch {
        FileHandle.standardError.write(Data("OCR failed for \(path): \(error)\n".utf8))
    }
}
