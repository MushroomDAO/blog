import json
from pathlib import Path
x={"direct_answer_given_cited":.54,"direct_answer_given_skipped":.22,"ratio":.54/.22,"difference_percentage_points":(54-22),"best_vs_average_cited_difference_percentage_points":71-48,"scope":"Arithmetic on author-reported aggregates; P(answer|cited) is not P(cited|answer); no causal or own citation experiment"}
assert x["difference_percentage_points"]==32
Path(__file__).with_name("evidence-math.json").write_text(json.dumps(x,indent=2))
print(json.dumps(x))
