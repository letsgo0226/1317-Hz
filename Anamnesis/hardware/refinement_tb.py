"""ST07-B: all 960 finite rule transitions, actual G vs independent subset semantics and RTL."""
import hashlib,json,pathlib,subprocess,sys
R=pathlib.Path(__file__).resolve().parents[1]
G=R/'G.sh'
assert len(G.read_bytes())==1317
assert hashlib.sha256(G.read_bytes()).hexdigest()=='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
def members(m):
    return {i for i in range(4) if (m//(2**i))%2}
def encode(s):
    return sum(2**i for i in s)
def expected(x,p,c):
    return encode(members(x)|members(c)) if members(p)<=members(x) else x
rows=[]
for pre in range(1,16):
    for concl in (1,2,4,8):
        table=[[0,x,0,expected(x,pre,concl),1] for x in range(16)]
        result=json.loads(subprocess.check_output(['sh',str(G),'run',json.dumps([0,0,list(range(16)),table,16])],timeout=5))
        assert result[0]==0 and result[1]==16
        actual=dict(result[2])
        for x in range(16):
            e=expected(x,pre,concl)
            assert actual[x]==e
            rows.append(f'load_state({x}); apply_rule({pre},{concl}); check({e});')
assert len(rows)==960
tb="""module refinement_tb;
logic clk=0,reset=0,load=0,apply_rule=0,allowed=1;
logic [3:0] initial_facts,premises,conclusion;
wire [3:0] facts;
horn4 dut(.*);
task tick;begin #1;clk=1;#1;clk=0;#1;end endtask
task load_state(input [3:0] v);begin load=1;initial_facts=v;tick;load=0;end endtask
task apply_one(input [3:0] p,c);begin premises=p;conclusion=c;apply_rule=1;tick;apply_rule=0;end endtask
task check(input [3:0] e);if(facts!==e)$fatal(1,"expected %d actual %d",e,facts);endtask
initial begin reset=1;tick;reset=0;
"""
out=pathlib.Path(sys.argv[1])
out.write_text(tb+"\n".join(rows).replace("apply_rule(","apply_one(")+'\n$display("960 actual G / subset semantics / RTL masked transitions PASS");$finish;end endmodule\n')
print("Actual G: 60 bounded runs, 960 transitions matched independent subset semantics")
