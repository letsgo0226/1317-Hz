import pathlib,sys,itertools
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import anamnesis as a
rows=[]
for f in range(16):
 for pre in range(1,16):
  for c in (1,2,4,8):
   e=a.mask_step(f,(pre,c))
   if (pre,c) in ((1,2),(3,4),(4,8),(8,1)):
    assert a.g_mask_step(f,(pre,c))==e
   rows.append(f'load_state({f}); apply({pre},{c},1); check({e});')
for f in range(16):
 rows.extend((f'load_state({f}); apply(1,2,0); check({f});',
              f'load_state({f}); apply(0,2,1); check({f});',
              f'load_state({f}); apply(1,3,1); check({f});',
              f'load_state({f}); allowed=0; load=1; initial_facts=~facts; tick; load=0; check({f}); allowed=1;'))
for f in range(16):
 rows.append(f'load_state({f}); saved=facts; reset=1;tick;reset=0;check(0); load_state(saved);check({f});')
# Unknown cyclic rules do not invent knowledge; explicit premises reach closure.
rows.append('load_state(0); apply(1,2,1);apply(2,1,1);check(0); load_state(1);apply(1,2,1);apply(2,4,1);apply(4,8,1);check(15);')
out="""module tb;
logic clk=0, reset=0, load=0, apply_rule=0, allowed=1;
logic [3:0] initial_facts,premises,conclusion,saved; wire [3:0] facts;
horn4 dut(.*);
task tick;begin #1;clk=1;#1;clk=0;#1;end endtask
task load_state(input [3:0] v);begin allowed=1;load=1;initial_facts=v;tick;load=0;end endtask
task apply(input [3:0] p,c,input logic a);begin premises=p;conclusion=c;allowed=a;apply_rule=1;tick;apply_rule=0;allowed=1;end endtask
task check(input [3:0] e);if(facts!==e)$fatal(1,"expected %d actual %d",e,facts);endtask
initial begin reset=1;tick;reset=0;
"""
pathlib.Path(sys.argv[1]).write_text(out+"\n".join(rows)+'\n$display("960 truth-table steps, 64 denied/invalid transitions, 16 reload cases, two closure cases; 64 G oracle steps");$finish;end endmodule\n')
