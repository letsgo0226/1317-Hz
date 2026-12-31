start even
accept end_even
reject end_odd
rule even 0 even 0 R
rule even 1 odd 1 R
rule odd 0 odd 0 R
rule odd 1 even 1 R
rule even _ end_even _ S
rule odd _ end_odd _ S
