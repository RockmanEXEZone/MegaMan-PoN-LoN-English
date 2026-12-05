@echo off
setlocal EnableDelayedExpansion

rem For LoN
echo Dumping CpCanvas
python tools\make_tpl_from_j.py ^
	"!PATH_TEMP!/j/CpCanvas.j" ^
	"CpCanvas" ^
	"--!APP_NAME!" ^
	--const_ids ^
		1639 1640 1641 1642 1643 1644 1645 1646 1647 1648 1649 1650 1651 1652 1653 1654 ^
		1655 1656 1657 1658 1821 1822 1910 1911 1912 1914 1915 1926 1927 1928 1929 1930 ^
		1931 1932 1933 1936 1937 1938 1939 1940 1941 1943 1946 1947 1948 1962 1979 1980 ^
		1981 1982 1983 1984 1985 2082 2083 2154 2161 2163 2242 2243 2244 2246 2267 2287 ^
		2298 2299 2322 2323 2324 2325 2326 2334 2379 2381 2382 2383 2384 2394 2398 2404 ^
		2407 2408 2417 2428 2429 2430 2431 2432 2433 2434 2435 2439 2441 2443 2444 2446 ^
		2447 2448 2449 2450 2451 2452 2453 2454 2455 2456 2457 2458 2459 2460 2461 2462 ^
		2463 2464 2465 2467 2468 2469 2470 2471 2472 2482 2500 2501 2502 2503 2504 2505 ^
		2506 2507 2508 2509 2510 2511 2512 2513 2514 2515 2516 2518 2519 2520 2521 2522 ^
		2523 2524 2525 2526 2527 ^
		1791 1793 1797 1798 1802 1804 1806 1807 1811 1814 1816 1817 1819 1900 1919 1958 ^
		1959 1960 2376 2377 2378 2388 2409 2410 2411 2412 2413 2436 2477 2491 2539 ^
	1> "!PATH_TPL!/CpCanvas.tpl" ^
	|| goto :error

echo Dumping CpDataDownload
python tools\make_tpl_from_j.py ^
	"!PATH_TEMP!/j/CpDataDownload.j" ^
	"CpDataDownload" ^
	"--!APP_NAME!" ^
	--const_ids ^
		39 43 44 49 50 54 66 ^
	1> "!PATH_TPL!/CpDataDownload.tpl" ^
	|| goto :error

echo Dumping Okimono
python tools\make_tpl_from_j.py ^
	"!PATH_TEMP!/j/Okimono.j" ^
	"Okimono" ^
	"--!APP_NAME!" ^
	--const_ids ^
		171 ^
	1> "!PATH_TPL!/Okimono.tpl" ^
	|| goto :error

echo Dumping new/sina_mes2.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/bin/!APP_NAME!/data/new/sina_mes2.dat" ^
	"new_sina_mes2" ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/new_sina_mes2.tpl" ^
	|| goto :error
echo Dumping new/sys_mes2.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/bin/!APP_NAME!/data/new/sys_mes2.dat" ^
	"new_sys_mes2" ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/new_sys_mes2.tpl" ^
	|| goto :error
echo Dumping quest/quest.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/bin/!APP_NAME!/data/quest/quest.dat" ^
	"quest_quest" ^
	--box-count 4 ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/quest_quest.tpl" ^
	|| goto :error

echo Dumping sp_jar11.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar11.dat" ^
	"sp_jar11" ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar11.tpl" ^
	|| goto :error
echo Dumping sp_jar12.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar12.dat" ^
	"sp_jar12" ^
	--line-count 2 ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar12.tpl" ^
	|| goto :error
echo Dumping sp_jar13.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar13.dat" ^
	"sp_jar13" ^
	--line-count 2 ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar13.tpl" ^
	|| goto :error
echo Dumping sp_jar15.dat
python tools\parse_e.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar15.dat" ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar11.dat" ^
	"sp_jar15" ^
	"--!APP_NAME!" ^
	"--replace_options" ^
	1> "!PATH_TPL!/sp_jar15.tpl" ^
	|| goto :error
echo Dumping sp_jar19.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar19.dat" ^
	"sp_jar19" ^
	--line-split=16 ^
	--line-count 1 ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar19.tpl" ^
	|| goto :error
echo Dumping sp_jar22.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar22.dat" ^
	"sp_jar22" ^
	--line-split=16 ^
	--line-count 1 ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar22.tpl" ^
	|| goto :error
echo Dumping sp_jar29.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar29.dat" ^
	"sp_jar29" ^
	--line-split=16 ^
	--line-count 1 ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar29.tpl" ^
	|| goto :error
echo Dumping sp_jar35.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar35.dat" ^
	"sp_jar35" ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar35.tpl" ^
	|| goto :error
echo Dumping sp_jar37.dat
python tools\make_tpl_from_txt.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar37.dat" ^
	"sp_jar37" ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar37.tpl" ^
	|| goto :error
echo Dumping sp_jar38.dat
python tools\make_tpl_from_txt.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar38.dat" ^
	"sp_jar38" ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar38.tpl" ^
	|| goto :error
echo Dumping sp_jar40.dat
python tools\make_tpl_from_txt.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar40.dat" ^
	"sp_jar40" ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar40.tpl" ^
	|| goto :error

for /L %%i in (1, 1, 9) do (
	echo Dumping scenario %%i
	python tools\parse_e.py ^
		--scenario ^
		"!PATH_TEMP!/bin/!APP_NAME!/data/scenario/%%i/e.jar" ^
		"!PATH_TEMP!/bin/!APP_NAME!/data/scenario/%%i/s.dat" ^
		"scenario_%%i" ^
		"--!APP_NAME!" ^
		"--replace_mail_ext" ^
		"--replace_options" ^
		1> "!PATH_TPL!/scenario_%%i.tpl" ^
		|| goto :error
)

for /L %%i in (1, 1, 64) do (
	echo Dumping quest %%i
	python tools\parse_e.py ^
		--quest ^
		"!PATH_TEMP!/bin/!APP_NAME!/data/quest/%%i/e.jar" ^
		"!PATH_TEMP!/bin/!APP_NAME!/data/quest/%%i/s.jar" ^
		"quest_%%i" ^
		"--!APP_NAME!" ^
		"--replace_mail_ext" ^
		"--replace_options" ^
		1> "!PATH_TPL!/quest_%%i.tpl" ^
		|| goto :error
)

echo Converting .tpl to .txt
"tools\TextPet.exe" ^
	Load-Plugins "tools\TextPet-plugins" ^
	Game "EXE!APP_NAME!" ^
	Read-Text-Archives "!PATH_TPL!" --format tpl --patch ^
	Write-Text-Archives "!PATH_TXT!" --format txt ^
	Write-Text-Archives "!PATH_TEMP!\jp.tpl" --single ^
	Write-Text-Archives "!PATH_TEMP!\jp.txt" --single ^
	|| goto :error

echo OK
exit /b 0

:error
echo Error
exit /b 1
