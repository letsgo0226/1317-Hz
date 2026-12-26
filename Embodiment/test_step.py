import json,subprocess,random,pathlib
r=random.Random(1317)
lines=[]
for i in range(100):
 q,s,nq,ns=[r.randrange(65536) for _ in range(4)]
 h=r.randrange(-32767,32767); d=r.choice([-1,0,1])
 rq=q if i%2 else (q+1)%65536
 # G starts with a dense tape; use head zero for actual oracle.
 out=json.loads(subprocess.check_output(['sh','1317-Hz.sh','run',json.dumps([q,0,[s],[[rq,s,nq,ns,d]],1])]))
 eq,eh,tape,_=out
 es=dict(tape)[0]
 expected_h=h+eh
 lines.append(f'q=16\'d{q}; symbol=16\'d{s}; rule_q=16\'d{rq}; rule_symbol=16\'d{s}; next_q=16\'d{nq}; next_symbol=16\'d{ns}; head={h}; move={d}; #1; if(q_out!==16\'d{eq} || symbol_out!==16\'d{es} || $signed(head_out)!=={expected_h} || overflow) $fatal(1,"case {i}");')
lines+=['q=1; rule_q=1; symbol=0; rule_symbol=0; head=32767; move=1; #1; if(!overflow || head_out!=32767) $fatal(1,"overflow");','$display("100 G oracle cases and overflow guard passed"); $finish;']
pathlib.Path('tb.sv').write_text('module tb; logic [15:0] q,symbol,rule_q,rule_symbol,next_q,next_symbol,q_out,symbol_out; logic signed [15:0] head,head_out; logic signed [1:0] move; logic matched,overflow; g_step dut(.*); initial begin\n'+'\n'.join(lines)+'\nend endmodule\n')
