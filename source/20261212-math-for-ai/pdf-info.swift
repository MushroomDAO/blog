import Foundation
import PDFKit
let url = URL(fileURLWithPath: CommandLine.arguments[1])
guard let doc = PDFDocument(url: url), doc.pageCount > 0 else { fatalError("PDF cannot be opened") }
let text = doc.string ?? ""
let result: [String: Any] = ["pages": doc.pageCount, "titlePresent": text.filter { !$0.isWhitespace }.contains("PracticalMathforAI"), "textExtracted": text.count, "scope": "Opened upstream prebuilt PDF with PDFKit; no local TeX rebuild, no full visual or formula audit"]
let data = try JSONSerialization.data(withJSONObject: result, options: [.prettyPrinted, .sortedKeys])
print(String(data: data, encoding: .utf8)!)
