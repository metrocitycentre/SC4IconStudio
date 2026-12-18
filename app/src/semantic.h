/* Small, deliberately drawn silhouettes. Coordinates use the same 100-unit
   grid as the architectural plans. Order matches make-plans.py. */
static const char* semanticDrawing[]={
 /* Billiard ball */
 "C 50 50 35; H 50 50 20; C 50 42 8; C 50 57 9; H 50 42 3; H 50 57 4",
 /* Pool table, pockets and balls */
 "R 17 25 66 50; Q 23 31 54 38; H 23 31 5; H 50 31 5; H 77 31 5; H 23 69 5; H 50 69 5; H 77 69 5; C 38 44 4; C 59 54 4; L 35 60 69 38 3",
 /* Cue and ball */
 "L 21 78 71 22 6; L 25 82 73 28 2; C 69 70 11; H 69 70 4",
 /* Swimming pool, ladder and water */
 "R 18 57 64 5; L 35 56 35 28 4; L 48 56 48 28 4; L 35 36 48 36 3; L 35 47 48 47 3; L 18 68 29 64 4; L 29 64 40 68 4; L 40 68 51 64 4; L 51 64 62 68 4; L 62 68 73 64 4; L 73 64 82 68 4; L 23 77 34 73 4; L 34 73 45 77 4; L 45 77 56 73 4; L 56 73 67 77 4; L 67 77 77 73 4",
 /* Motor race circuit */
 "E 50 50 39 26; O 50 50 27 15; L 29 67 40 60 3; R 72 43 6 15; Q 72 46 3 3; Q 75 49 3 3; Q 72 52 3 3; Q 75 55 3 3",
 /* Horse racing, horse head */
 "P 23 75 29 57 42 48 48 35 44 22 55 30 64 24 65 34 78 47 75 56 65 58 56 51 49 66 46 78; H 63 40 3; L 27 79 68 79 4",
 /* Toronto City Hall, curved paired towers and council chamber */
 "P 17 32 24 27 32 25 39 78 29 81 23 65 19 48; P 68 17 77 20 83 25 78 49 72 67 65 80 58 78; Q 21 38 11 3; Q 23 48 11 3; Q 25 58 11 3; Q 67 30 12 3; Q 65 40 12 3; Q 63 50 11 3; E 50 68 21 7; R 36 74 28 5; R 25 81 50 4",
 /* CN Tower */
 "L 50 5 50 27 3; P 47 26 53 26 56 71 65 84 56 84 50 71 44 84 35 84 44 71; E 50 34 16 7; R 37 34 26 4; Q 39 33 22 3; R 42 43 16 3",
 /* Eiffel Tower */
 "L 50 10 26 83 5; L 50 10 74 83 5; L 39 45 61 45 4; L 33 62 67 62 5; L 38 48 65 61 3; L 62 48 35 61 3; L 32 64 53 45 3; L 20 84 32 84 4; L 68 84 80 84 4; L 39 63 50 75 3; L 61 63 50 75 3",
 /* Big Ben */
 "R 34 38 32 47; P 30 36 50 12 70 36; R 38 24 24 15; C 50 49 11; H 50 49 8; L 50 43 50 49 2; L 50 49 55 51 2; Q 39 64 5 15; Q 48 64 5 15; Q 57 64 5 15; R 30 83 40 5",
 /* Space Needle */
 "L 50 9 50 25 3; E 50 30 25 8; R 32 34 36 5; L 42 39 33 84 5; L 50 39 50 84 4; L 58 39 67 84 5; R 27 83 46 4",
 /* Empire State Building */
 "R 27 55 46 30; R 34 35 32 22; R 41 23 18 14; L 50 9 50 25 4; Q 34 61 6 17; Q 47 61 6 17; Q 60 61 6 17; Q 40 40 6 12; Q 54 40 6 12; R 23 83 54 4",
 /* Tower Bridge */
 "R 26 34 13 44; R 61 34 13 44; P 24 34 32 19 41 34; P 59 34 67 19 76 34; L 38 44 62 44 5; L 38 58 50 64 3; L 50 64 62 58 3; R 16 73 68 6; Q 29 42 7 8; Q 64 42 7 8"
};
typedef struct {const char *phrase,*plan;} SemanticAlias;
static const SemanticAlias semanticAliases[]={
 {"pool table","Pool table"},{"billiard table","Pool table"},{"billiards table","Pool table"},
 {"pool cue","Pool cue"},{"billiard cue","Pool cue"},{"snooker cue","Pool cue"},
 {"billiard ball","Billiard ball"},{"billiards","Billiard ball"},{"billiard","Billiard ball"},
 {"snooker","Billiard ball"},{"eight ball","Billiard ball"},{"8 ball","Billiard ball"},
 {"pool hall","Billiard ball"},{"pool billiards","Billiard ball"},
 {"swimming pool","Swimming pool"},{"swimming pools","Swimming pool"},{"swim pool","Swimming pool"},
 {"horse racetrack","Horse racetrack"},{"horse race track","Horse racetrack"},{"horse racing","Horse racetrack"},{"racecourse","Horse racetrack"},
 {"racetrack","Race track"},{"race track","Race track"},{"racing circuit","Race track"},{"motor racing","Race track"},
 {"toronto city hall","Toronto City Hall"},{"toronto new city hall","Toronto City Hall"},{"new city hall","Toronto City Hall"},
 {"cn tower","CN Tower"},{"eiffel tower","Eiffel Tower"},{"big ben","Big Ben"},{"elizabeth tower","Big Ben"},
 {"space needle","Space Needle"},{"empire state building","Empire State Building"},{"tower bridge","Tower Bridge"}
};
