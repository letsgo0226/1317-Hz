import json,collections,pathlib
j=json.loads(pathlib.Path("g_xc7.json").read_text())
m=j["modules"]["g_top"]
cells=collections.Counter(c["type"] for c in m["cells"].values())
ports=sum(len(p["bits"]) for p in m["ports"].values())
report={"target_family":"xc7","top":"g_top","cell_types":dict(sorted(cells.items())),"top_port_bits":ports,"total_cells":sum(cells.values()),"placement_verified":False,"timing_verified":False,"board_selected":False}
assert cells
report["metadata_cells"] = {t:n for t,n in cells.items() if t == "$scopeinfo"}
report["unmapped_cells"] = {t:n for t,n in cells.items() if t.startswith("$") and t != "$scopeinfo"}
print("Internal cell audit:", report["unmapped_cells"], "metadata:", report["metadata_cells"])
assert not report["unmapped_cells"], "unmapped internal cells"
pathlib.Path("fpga-resource-audit.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
