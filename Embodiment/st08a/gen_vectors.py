"""Generate finite testbench from actual original G, not an RTL mirror."""
import random,json,subprocess,pathlib,hashlib,sys
root=pathlib.Path(__file__).resolve().parents[2]; core=root/'1317-Hz.sh'
assert hashlib.sha256(core.read_bytes()).hexdigest()=='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
rng=random.Random(1317)
cases=[
 [0,0,[],[],0],
 [0,0,[0],[[0,0,0,0,0]],0],
 [0,0,[],[[0,0,1,0,-1]],1],
 [0,-1,[],[[0,0,0,1,-1],[0,1,0,0,1]],5],
 [65535,-128,[0],[],100000],
 [0,127,[],[[0,0,1,2,0]],1],
 [0,0,[],[[0,0,0,0,0]],100000],
]
for _ in range(48):
 keys=list({(rng.randrange(4),rng.randrange(4)) for _ in range(18)})
 rules=[[q,b,rng.randrange(4),rng.randrange(4),rng.choice([-1,0,1])] for q,b in keys]
 cases.append([rng.randrange(4),rng.randrange(-8,9),[rng.randrange(4) for _ in range(rng.randrange(9))],rules,rng.randrange(20)])
def query(x):
 return json.loads(subprocess.check_output(['sh',str(core),'run',json.dumps(x,separators=(',',':'))],timeout=4))
results=[query(x) for x in cases]
def s9(n):return (f"-9'sd{-n}" if n<0 else f"9'sd{n}")
def s2(n):return (f"-2'sd{-n}" if n<0 else f"2'sd{n}")
out=['''`timescale 1ns/1ps
module strict_tb;
 logic clk=0,reset=0,start=0,load_tape=0,load_rule=0;
 logic [7:0] addr; logic [15:0] tape_in,initial_q,rule_q,rule_symbol,next_q,next_symbol;
 logic signed [8:0] initial_head; logic [16:0] steps;
 logic signed [1:0] move;
 wire [15:0] q,tape_out; wire signed [8:0] head; wire tape_present,busy,halted,fault;
 wire [16:0] executed;
 g_run_strict dut(.*);
 always #5 clk=~clk;
 task tick; @(negedge clk); endtask
 task clear; begin tick();reset=1;tick();reset=0;tick();end endtask
 task put(input integer a,b); begin addr=a;tape_in=b;load_tape=1;tick();load_tape=0;end endtask
 task rule(input integer a,b,c,d,e,f,input logic signed[1:0] m);
 begin addr=a;rule_q=b;rule_symbol=c;next_q=d;next_symbol=e;move=m;load_rule=1;tick();load_rule=0;end endtask
 task run(input integer q0,input logic signed[8:0] h0,input integer n);
 begin initial_q=q0;initial_head=h0;steps=n;start=1;tick();start=0;
   for(integer i=0;i<n+3 && busy;i=i+1) tick();
   if(busy) $fatal(1,"timeout");
 end endtask
 task cellcheck(input integer a,b,c); begin addr=a;#1; if(tape_present!==1'(b) || tape_out!==16'(c)) $fatal(1,"tape disagreement at %0d",a);end endtask
 initial begin
 tick();''']
for i,(x,y) in enumerate(zip(cases,results)):
 q,h,t,r,n=x;Q,H,T,halt=y
 assert -128<=H<=127 and all(-128<=j<=127 for j,b in T)
 out.append('  clear();')
 for addr,b in enumerate(t):out.append(f'  put({addr+128},{b});')
 for j,(a,b,c,d,e) in enumerate(r):out.append(f'  rule({j},{a},{b},{c},{d},0,{s2(e)});')
 out.append(f"  run({q},{s9(h)},{n}); if(fault || q!==16'd{Q} || head!=={s9(H)} || halted!==1'b{int(halt)}) $fatal(1,\"case {i} q=%0d head=%0d halted=%0b fault=%0b executed=%0d\",q,head,halted,fault,executed);")
 expected=dict(T)
 for j in range(-128,128):out.append(f'  cellcheck({j+128},{int(j in expected)},{expected.get(j,0)});')
out+=['  clear(); rule(0,0,0,1,1,0,0); rule(1,0,0,2,2,0,0); if(!fault) $fatal(1,"duplicate accepted");',
 '  clear(); rule(0,0,0,1,1,0,-1); run(0,-128,1); if(!fault || executed!=0) $fatal(1,"boundary fault");',
 '  clear(); run(0,0,100001); if(!fault) $fatal(1,"budget fault");',
 '  clear(); run(0,128,0); if(!fault) $fatal(1,"head fault");',
 f'  $display("ST08A STRICT RUN: {len(cases)} actual-G vectors, {len(cases)*256} cells, 4 fault cases"); $finish;',
 ' end\nendmodule']
pathlib.Path(sys.argv[1]).write_text('\n'.join(out)+'\n')
print(json.dumps({'actual_G_vectors':len(cases),'expected_tape_cell_checks':len(cases)*256,'rtl_execution':'pending','all_actual_shell_calls_passed':True}))
