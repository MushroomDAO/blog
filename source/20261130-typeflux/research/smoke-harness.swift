import Foundation
@main struct Smoke {
 static func main() throws {
  let root=FileManager.default.temporaryDirectory.appendingPathComponent("typeflux-smoke-"+UUID().uuidString)
  try FileManager.default.createDirectory(at:root,withIntermediateDirectories:true)
  defer { try? FileManager.default.removeItem(at:root) }
  var checks=0
  func check(_ ok:Bool,_ label:String){precondition(ok,label);checks+=1;print("PASS \(checks): \(label)")}
  let p=root.appendingPathComponent("state.json")
  try AskPrivateFile.write(Data("first".utf8),to:p)
  try AskPrivateFile.write(Data("second".utf8),to:p)
  check(try String(contentsOf:p,encoding:.utf8)=="second","replacement preserves final content")
  check((try FileManager.default.attributesOfItem(atPath:p.path)[.posixPermissions]as? NSNumber)?.intValue==0o600,"snapshot permissions 0600")
  check(try FileManager.default.contentsOfDirectory(atPath:root.path)==["state.json"],"successful write leaves no staging directory")
  let target=root.appendingPathComponent("target"),link=root.appendingPathComponent("link")
  try Data("untouched".utf8).write(to:target)
  try FileManager.default.createSymbolicLink(at:link,withDestinationURL:target)
  try AskPrivateFile.write(Data("saved".utf8),to:link)
  check(try String(contentsOf:target,encoding:.utf8)=="untouched","replacing final symlink leaves target unchanged")
  check(try FileManager.default.attributesOfItem(atPath:link.path)[.type]as? FileAttributeType == .typeRegular,"link replaced by regular snapshot")
  let directory=root.appendingPathComponent("directory");try FileManager.default.createDirectory(at:directory,withIntermediateDirectories:false)
  do {try AskPrivateFile.write(Data("bad".utf8),to:directory);fatalError("must fail directory replacement") }catch {check(true,"directory target rejected")}
  check(!(try FileManager.default.contentsOfDirectory(atPath:root.path)).contains(where:{$0.hasPrefix(".ask-")}),"failure cleans staging directory")
  var progress=OllamaPullProgress()
  try progress.apply(line:#"{"digest":"a","total":100,"completed":140}"#)
  try progress.apply(line:#"{"digest":"b","total":300,"completed":20}"#)
  check(progress.total==400 && progress.completed==120,"download bytes sum layers and cap completion")
  try progress.apply(line:#"{"status":"success"}"#)
  check(progress.succeeded,"download success event recorded")
  do{try progress.apply(line:#"{"error":"model not found"}"#);fatalError("must throw server error")}catch{check(error.localizedDescription=="model not found","server error preserved")}
  print("10 behavioral assertions passed. Original 2 source files, custom synthetic harness; no app/ASR/LLM/OS UI/network/security certification.")
 }
}
