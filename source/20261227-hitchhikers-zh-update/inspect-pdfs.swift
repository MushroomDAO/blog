import Foundation
import PDFKit
for arg in CommandLine.arguments.dropFirst() {
 let url=URL(fileURLWithPath:arg)
 guard let doc=PDFDocument(url:url) else { fatalError("Cannot read PDF") }
 var pages:[[String:Any]]=[]
 for n in [0,1,2,3,4,5,6,20,50,100,200,doc.pageCount-1] {
  if n >= 0 && n < doc.pageCount,let text=doc.page(at:n)?.string { pages.append(["pdfPage":n+1,"text":String(text.prefix(2200)),"cjkCharacters":text.unicodeScalars.filter{$0.value>=0x4E00 && $0.value<=0x9FFF}.count]) }
 }
 let obj:[String:Any]=["file":arg,"pageCount":doc.pageCount,"samplePages":pages]
 let data=try! JSONSerialization.data(withJSONObject:obj,options:[.prettyPrinted,.sortedKeys,.withoutEscapingSlashes]);let dest=URL(fileURLWithPath:"/tmp/mycelium-hitchhikers-zh/"+url.deletingPathExtension().lastPathComponent+"-inspection.json");try! data.write(to:dest);print(arg+" pages="+String(doc.pageCount))
}
