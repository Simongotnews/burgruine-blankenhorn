#!/bin/bash
# Schneidet CC0-Aufnahmen (BigSoundBank, Joseph SARDIN) zu einzelnen Rufen. Aufruf: laute.sh <Ordner mit ogg> <Zielordner>
s(){ ffmpeg -nostdin -v error -y -ss $3 -t $4 -i "$Q/$2.ogg" -ac 1 -ar 32000 -af "highpass=f=${5:-90},afade=t=in:d=0.015,areverse,afade=t=in:d=0.06,areverse,loudnorm=I=-20:TP=-2:LRA=11" -ar 32000 -b:a 56k "$Z/$1.mp3"; }
Q="$1";Z="$2"
n=0;for i in 2343 2344 2345 2346 2347 2348 2349 2350 2351;do s schaf_$n $i 0 1.1 150;n=$((n+1));done
s kuh_0 2382 0 2.5; s kuh_1 2383 0.4 2.3; s kuh_2 2384 0.33 2.2; s kuh_3 2385 0.75 2.5; s kuh_4 2386 0.4 2; s kuh_5 0546 0.5 1.95; s kuh_6 0546 3 2.3
s huhn_0 0975 0 2.1 250; s huhn_1 0975 2.3 1.85 250; s huhn_2 0975 15.1 4.2 250; s huhn_3 0976 1.2 1.75 250; s huhn_4 0453 0 0.95 250; s huhn_5 0453 1.5 0.8 250; s huhn_6 0282 0.3 4 250; s huhn_7 0282 9.2 4 250
s scheuch_0 1040 0 0.8 250; s scheuch_1 1040 1.35 0.45 250; s scheuch_2 1040 2.5 0.55 250; s scheuch_3 1040 4.1 0.55 250
s hahn_0 0104 1.6 2.4 200; s hahn_1 0440 0 2.27 200; s hahn_2 0283 0 2.3 200; s hahn_3 0474 0.4 2.1 200
s vogel_0 3474 0.5 1.5 900; s vogel_1 3483 0 2.4 900; s vogel_2 3486 0.28 2.4 900; s vogel_3 3489 0.27 1.9 900; s vogel_4 3493 0.28 2.6 900; s vogel_5 3497 0.4 2.1 900; s vogel_6 3503 0.58 2.4 900
s kraehe_0 3461 0 0.6 300; s kraehe_1 3462 0 2 300; s kraehe_2 3464 0 1.6 300; s kraehe_3 2764 0 0.32 300
s pferd_0 0511 0 2.6; s pferd_1 0863 0 1.6; s pferd_2 0287 0 0.62
s amboss_0 3590 1.18 0.95 200; s amboss_1 3590 2.22 0.95 200; s amboss_2 3590 3.22 0.95 200
s huf_0 0496 0.42 0.12; s huf_1 0496 1.96 0.12; s huf_2 0496 2.74 0.12; s huf_3 0496 3.5 0.12; s huf_4 0496 5.06 0.12
