import Foundation
import LetItBrewCore
let now=Date(timeIntervalSince1970:1700000000)
func session(_ state:SessionState,_ id:String="a")->SessionRecord{SessionRecord(id:id,tool:"claude",state:state,detail:nil,cwd:"/tmp/fixture",pid:1,updatedAt:now)}
let working=session(.working),idle=session(.idle),waiting=session(.waiting)
func p(_ battery:Bool=false,_ percent:Int=100,_ thermal:ProcessInfo.ThermalState = .nominal,_ trusted:Bool=true)->PowerState{PowerState(onBattery:battery,batteryPercent:percent,thermal:thermal,trusted:trusted)}
var results:[[String:Any]]=[]
func check(_ name:String,_ sessions:[SessionRecord],_ power:PowerState=p(),_ settings:Settings=Settings(),_ expected:Bool){let d=decide(sessions:sessions,now:now,settings:settings,power:power);precondition(d.holdSystem==expected,name);results.append(["case":name,"holdSystem":d.holdSystem,"holdLidClosed":d.holdLidClosed,"reason":d.reason])}
check("working holds",[working],p(),Settings(),true)
check("all idle releases",[idle],p(),Settings(),false)
check("no sessions releases",[],p(),Settings(),false)
check("last working retains hold",[idle,session(.working,"b")],p(),Settings(),true)
check("battery15 releases",[working],p(true,15),Settings(),false)
check("battery20 inclusive releases",[working],p(true,20),Settings(),false)
check("battery21 holds",[working],p(true,21),Settings(),true)
check("AC battery15 still holds",[working],p(false,15),Settings(),true)
var connected=Settings();connected.onlyWhileConnectedToPower=true
check("connected-only unplugged releases",[working],p(true,90),connected,false)
check("connected-only AC holds",[working],p(false,90),connected,true)
check("thermal serious releases",[working],p(false,100,.serious),Settings(),false)
check("thermal critical releases",[working],p(false,100,.critical),Settings(),false)
check("thermal fair holds",[working],p(false,100,.fair),Settings(),true)
check("untrusted power releases",[working],p(false,100,.nominal,false),Settings(),false)
check("waiting without running approval releases",[waiting],p(),Settings(),false)
let json=try JSONSerialization.data(withJSONObject:["scope":"Original pure decide function, synthetic state snapshots only; no IOKit hardware or power changes","checks":results.count,"passed":results.count,"cases":results],options:[.prettyPrinted,.sortedKeys]);print(String(decoding:json,as:UTF8.self))
