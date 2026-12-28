// Texterkennung mit Apple Vision, offline. Aufruf: lesen <bild> -> JSON
import Foundation
import Vision
let u=URL(fileURLWithPath:CommandLine.arguments[1]);let r=VNRecognizeTextRequest()
r.recognitionLevel = .accurate;r.usesLanguageCorrection=false;r.recognitionLanguages=["de-DE"];r.minimumTextHeight=0
do{try VNImageRequestHandler(url:u).perform([r])}catch{FileHandle.standardError.write("\(error)\n".data(using:.utf8)!);exit(1)}
let z=(r.results ?? []).compactMap{o->[String:Any]? in guard let c=o.topCandidates(1).first else{return nil};let b=o.boundingBox;return["text":c.string,"sicher":Double(c.confidence),"x":b.minX,"y":1-b.maxY,"b":b.width,"h":b.height]}
print(String(data:try! JSONSerialization.data(withJSONObject:z),encoding:.utf8)!)
