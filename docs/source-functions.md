# Legacy source function inventory

Generated from the preserved v0.3.0 source. Line numbers refer to the snapshot. Includes static and public function definitions. Headers contain data tables and declarations.

## custom.c

| Line | Function |
|---:|---|
| 15 | `clamp` |
| 17 | `number` |
| 22 | `inside` |
| 28 | `nearline` |
| 37 | `renderdrawing` |
| 92 | `findstring` |
| 107 | `normalizedrawing` |
| 124 | `append` |
| 127 | `jsontext` |
| 136 | `failwith` |
| 137 | `logdetail` |
| 144 | `builddrawingrequest` |
| 181 | `planwithmodel` |
| 214 | `ollama` |
| 258 | `aiworker` |

## grid.c

| Line | Function |
|---:|---|
| 3 | `matchesquery` |
| 14 | `addnum` |
| 19 | `refreshgrid` |
| 35 | `selectgrid` |
| 40 | `drawgrid` |

## import.c

| Line | Function |
|---:|---|
| 17 | `imageformat` |
| 23 | `pickimage` |
| 29 | `clearimport` |
| 35 | `loadimage` |
| 58 | `drawcircle` |

## logging.c

| Line | Function |
|---:|---|
| 9 | `digits` |
| 10 | `datestamp` |
| 13 | `logline` |
| 23 | `logcode` |
| 30 | `prunelog` |

## main.c

| Line | Function |
|---:|---|
| 41 | `len` |
| 42 | `copy` |
| 43 | `cat` |
| 44 | `ascii` |
| 45 | `memset` |
| 46 | `memcpy` |
| 75 | `sel` |
| 76 | `add` |
| 77 | `setsel` |
| 79 | `iconindex` |
| 80 | `fillicons` |
| 92 | `auxsubs` |
| 102 | `subs` |
| 108 | `subchanged` |
| 112 | `over` |
| 119 | `menuring` |
| 124 | `generate` |
| 158 | `be32` |
| 159 | `crc` |
| 161 | `chunk` |
| 164 | `encode` |
| 172 | `settings` |
| 183 | `persist` |
| 190 | `dirs` |
| 206 | `browse` |
| 210 | `slug` |
| 216 | `savepng` |
| 263 | `updateprogress` |
| 276 | `cancelrequest` |
| 295 | `checkslot` |
| 296 | `themeSend` |
| 303 | `checkclick` |
| 304 | `child` |
| 318 | `control` |
| 321 | `status` |
| 328 | `aicontrols` |
| 332 | `setright` |
| 340 | `darkframe` |
| 345 | `newdialog` |
| 353 | `closedialog` |
| 362 | `manageworker` |
| 366 | `manageollama` |
| 380 | `settingsdialog` |
| 395 | `aboutdialog` |
| 413 | `eggphoto` |
| 420 | `eggdialog` |
| 427 | `closeegg` |
| 430 | `generatingdialog` |
| 451 | `dialogproc` |
| 507 | `gentext` |
| 535 | `fillcolor` |
| 538 | `drawtab` |
| 545 | `pagecontrol` |
| 551 | `tabavailable` |
| 552 | `switchpage` |
| 564 | `makefonts` |
| 573 | `refont` |
| 582 | `fitfonts` |
| 588 | `changedpi` |
| 595 | `popupmenu` |
| 601 | `drawmenu` |
| 606 | `wndproc` |
| 801 | `entry` |

## ollama-service.c

| Line | Function |
|---:|---|
| 16 | `httprequest` |
| 36 | `hasliteral` |
| 39 | `pingollama` |
| 44 | `findollama` |
| 52 | `checkmodel` |
| 56 | `endowned` |
| 60 | `launchollama` |
| 75 | `loadmodel` |
| 79 | `startworker` |
| 90 | `startai` |
| 98 | `stopai` |
| 105 | `aistartresult` |

## stream.c

| Line | Function |
|---:|---|
| 16 | `httpcallback` |
| 24 | `cancelled` |
| 25 | `awaithttp` |
| 33 | `preparewait` |
| 34 | `streamrequest` |

## support.c

| Line | Function |
|---:|---|
| 13 | `sfadd` |
| 18 | `sflabel` |
| 19 | `sfedit` |
| 22 | `sfchecked` |
| 23 | `sfappend` |
| 24 | `sffield` |
| 27 | `sfhide` |
| 30 | `sfshotclear` |
| 33 | `sfshotload` |
| 38 | `sfcapture` |
| 59 | `sfdiagnostics` |
| 79 | `sfbuild` |
| 90 | `sfvalidate` |
| 96 | `sfstage` |
| 103 | `supportdialog` |
| 139 | `sfdeliver` |
| 150 | `sfcommand` |
| 161 | `sfpaint` |

## theme.c

| Line | Function |
|---:|---|
| 12 | `scaleX` |
| 13 | `scaleY` |
| 14 | `themeregister` |
| 17 | `themelayout` |
| 34 | `blendcolor` |
| 37 | `themedbutton` |
| 67 | `themelabelregister` |
| 70 | `drawlabel` |
| 92 | `comboproc` |
| 109 | `themecombo` |
| 110 | `drawcheckbox` |
| 124 | `drawcombo` |
| 132 | `themebackground` |
| 141 | `themeinitips` |
| 149 | `themetip` |

## trace.c

| Line | Function |
|---:|---|
| 12 | `colorDiff` |
| 17 | `histQuantile` |
| 20 | `makeMask` |
| 68 | `maskAt` |
| 69 | `addEdge` |
| 70 | `traceContours` |
| 105 | `rasterContours` |
| 139 | `makeColorSprite` |
| 153 | `vectorizeimage` |

