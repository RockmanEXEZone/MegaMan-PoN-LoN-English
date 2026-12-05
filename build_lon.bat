@echo off
setlocal EnableDelayedExpansion

set "APP_NAME=LoN"
set "PATCH_VERSION=1.1.0"
set "PATH_IN=!APP_NAME!_in"
set "PATH_OUT=!APP_NAME!_out"
set "PATH_TPL=!APP_NAME!_temp\tpl"
set "PATH_TXT=!APP_NAME!_temp\txt"
set "PATH_TEMP=!APP_NAME!_temp"

if /I [%1]==[clean] (
	if exist "!PATH_OUT!" rmdir "!PATH_OUT!" /S /Q || goto :error
	if exist "!PATH_TPL!" rmdir "!PATH_TPL!" /S /Q || goto :error
	if exist "!PATH_TXT!" rmdir "!PATH_TXT!" /S /Q || goto :error
	if exist "!PATH_TEMP!" rmdir "!PATH_TEMP!" /S /Q || goto :error
	goto :done
) else if /I [%1]==[local] (
	set "JAM_NAME=!APP_NAME!_local"
	set "TEXTPET_EN=Insert-Text-Boxes "!APP_NAME!_txt\en" --recursive"
	set "TEXTPET_HTTP=Insert-Text-Boxes "!APP_NAME!_txt\http_local" --recursive"
	set "PATCHER_JP="
	set "PATCH_NAME=MegaMan-LoN-English"
) else if /I [%1]==[jp] (
	set "JAM_NAME=!APP_NAME!_trez"
	set "TEXTPET_EN=Insert-Text-Boxes "!APP_NAME!_txt\jp" --recursive"
	set "TEXTPET_HTTP=Insert-Text-Boxes "!APP_NAME!_txt\http_trez" --recursive"
	set "PATCHER_JP=--jp"
	set "PATCH_NAME=RockmanEXE-LoN-Japanese"
) else (
	set "JAM_NAME=!APP_NAME!_trez"
	set "TEXTPET_EN=Insert-Text-Boxes "!APP_NAME!_txt\en" --recursive"
	set "TEXTPET_HTTP=Insert-Text-Boxes "!APP_NAME!_txt\http_trez" --recursive"
	set "PATCHER_JP="
	set "PATCH_NAME=MegaMan-LoN-English"
)

rem Change to UTF-8
chcp 65001

call "env.bat" || goto :error

if exist "!PATH_TEMP!" rmdir "!PATH_TEMP!" /S /Q || goto :error
if not exist "!PATH_TEMP!" mkdir "!PATH_TEMP!" || goto :error
if not exist "!PATH_TEMP!\bin" mkdir "!PATH_TEMP!\bin" || goto :error
if not exist "!PATH_TEMP!\sp" mkdir "!PATH_TEMP!\sp" || goto :error
if not exist "!PATH_TPL!" mkdir "!PATH_TPL!" || goto :error
if not exist "!PATH_TXT!" mkdir "!PATH_TXT!" || goto :error

pushd "!PATH_7Z!" || goto :error
	set "PATH_7Z_ABS=!CD!"
popd
pushd "!PATH_TEMP!" || goto :error
	set "PATH_TEMP_ABS=!CD!"
popd

if exist "!PATH_OUT!\sp\!APP_NAME!.sp" (
	echo Using existing scratchpad file...
	copy "!PATH_OUT!\sp\!APP_NAME!.sp" "!PATH_TEMP!\sp\!APP_NAME!.sp"
) else (
	echo Using blank scratchpad file...
	copy "!PATH_IN!\sp\!APP_NAME!.sp" "!PATH_TEMP!\sp\!APP_NAME!.sp"
)

echo Extracting !APP_NAME!.jar...
"!PATH_7Z!\7z.exe" x "!PATH_IN!\bin\!APP_NAME!.jar" "-o!PATH_TEMP!\bin\!APP_NAME!" -aoa || goto :error

echo Extracting !APP_NAME!.sp...
python "tools\extract_sp.py" "--!APP_NAME!" "!PATH_IN!\sp\!APP_NAME!.sp" "!PATH_TEMP!\sp\!APP_NAME!" || goto :error

echo Decompiling classes...
if not exist "!PATH_TEMP!\j" mkdir "!PATH_TEMP!\j" || goto :error
for %%f in ("!PATH_TEMP!\bin\!APP_NAME!\app\*.class") do (	
	"tools\krak2.exe" ^
		dis --roundtrip ^
		--out "!PATH_TEMP!\j\%%~nf.j" ^
		"!PATH_TEMP!\bin\!APP_NAME!\app\%%~nf.class" ^
		|| goto :error
)

call "tools\dump_all_text_lon.bat" || goto :error

echo Inserting text boxes...
"tools\TextPet.exe" ^
	Load-Plugins "tools\TextPet-plugins" ^
	Game "EXE!APP_NAME!" ^
	Read-Text-Archives "!PATH_TPL!" --format tpl ^
	Read-Text-Archives "!APP_NAME!_tpl" --format tpl --patch ^
	!TEXTPET_EN! ^
	!TEXTPET_HTTP! ^
	Write-Text-Archives "!PATH_TEMP!\tpl" --format tpl ^
	Write-Text-Archives "!PATH_TEMP!\txt" --format txt ^
	Write-Text-Archives "!PATH_TEMP!\out.tpl" --single ^
	Write-Text-Archives "!PATH_TEMP!\out.txt" --single ^
	|| goto :error

if /I [%1]==[jp] (
	echo Applying class patches...
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\CpCanvas-FixMaxZennyBugFragDisplay.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\CpCanvas-MenuMake-AddFolder3.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\CpCanvas-MultiSelect.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\CpCanvas-FixRegularChipIconInConsecutiveBattles.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\CpCanvas-FixPAWithTransArm.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\CpCanvas-FixFolderScroll.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\CpCanvas-BusterMaxMode.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\Attack-BusterMaxMode.patch" ^
		"!PATH_TEMP!\j\Attack.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\CpCanvas-Backgrounds.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\BtPanel-Backgrounds.patch" ^
		"!PATH_TEMP!\j\BtPanel.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\CpCanvas-BackgroundsOption.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\Ene-FixBugChecker.patch" ^
		"!PATH_TEMP!\j\Ene.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\jp\CpCanvas-FixChipSortByAttack.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error

	echo Replacing compiled strings in CpCanvas...
	python "tools\insert_str_in_j.py" ^
		"!PATH_TEMP!\txt\CpCanvas.txt" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error

	echo Replacing compiled strings in CpDataDownload...
	python "tools\insert_str_in_j.py" ^
		"!PATH_TEMP!\txt\CpDataDownload.txt" ^
		"!PATH_TEMP!\j\CpDataDownload.j" ^
		"!PATH_TEMP!\j\CpDataDownload.j" ^
		|| goto :error

	echo Importing images...
	copy /Y "!APP_NAME!_img\ui_menu_jp.gif" "!PATH_TEMP!\sp\!APP_NAME!\sp_jar2\img_2.gif" ^
		|| goto :error
	copy /Y "!APP_NAME!_img\chipicon.gif" "!PATH_TEMP!\sp\!APP_NAME!\sp_jar2\img_8.gif" ^
		|| goto :error
	copy /Y "!APP_NAME!_img\haikei.dat" "!PATH_TEMP!\bin\!APP_NAME!\data\new\haikei.dat" ^
		|| goto :error

	echo Building image files...
	python "tools\make_img.py" ^
		"!APP_NAME!_img\ui_menu_jp.img.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar0\img_58.bin" ^
		|| goto :error
) else (
	echo Applying class patches...
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-FixMaxZennyBugFragDisplay.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-AdjustBugFragsItemName.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-SetUp-RightAlignGameName.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-Menu-AdjustBugFragsUnlockerCount.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-Title2-CenterChapterNumber.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-MenuMake-AdjustBusterAttackChargeLV.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-MenuMake-MovePETScreenLabelsToRight.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-Menu-AdjustSkillNameSpacing.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-Menu-AdjustLibraryHeaderArrow.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-AutoYesNoSpacing.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-RemoveSpaceBeforeFullEnergyCount.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-BattleMain-MoveBugFragsToRight.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-Title2-AdjustUpdateToChapter.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-Shop-MoveChipCodeToLeft.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-MenuMake-AddFolder3.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-Shop-MoveBugFragsToRight.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-MultiSelect.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-FixRegularChipIconInConsecutiveBattles.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-FixPAWithTransArm.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-FixFolderScroll.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-RightAlignChipCount.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-BusterMaxMode.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\Attack-BusterMaxMode.patch" ^
		"!PATH_TEMP!\j\Attack.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-Backgrounds.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\BtPanel-Backgrounds.patch" ^
		"!PATH_TEMP!\j\BtPanel.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-BackgroundsOption.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\Ene-FixBugChecker.patch" ^
		"!PATH_TEMP!\j\Ene.j" ^
		|| goto :error
	"!PATH_PATCH!" --ignore-whitespace ^
		-i "!APP_NAME!_patches\en\CpCanvas-FixChipSortByAttack.patch" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error

	echo Replacing compiled strings in CpCanvas...
	python "tools\insert_str_in_j.py" ^
		"!PATH_TEMP!\txt\CpCanvas.txt" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		"!PATH_TEMP!\j\CpCanvas.j" ^
		|| goto :error

	echo Replacing compiled strings in CpDataDownload...
	python "tools\insert_str_in_j.py" ^
		"!PATH_TEMP!\txt\CpDataDownload.txt" ^
		"!PATH_TEMP!\j\CpDataDownload.j" ^
		"!PATH_TEMP!\j\CpDataDownload.j" ^
		|| goto :error

	echo Replacing compiled strings in Okimono...
	python "tools\insert_str_in_j.py" ^
		"!PATH_TEMP!\txt\Okimono.txt" ^
		"!PATH_TEMP!\j\Okimono.j" ^
		"!PATH_TEMP!\j\Okimono.j" ^
		|| goto :error

	echo Importing images...
	copy /Y "!APP_NAME!_img\ui_battle.gif" "!PATH_TEMP!\sp\!APP_NAME!\sp_jar2\img_1.gif" ^
		|| goto :error
	copy /Y "!APP_NAME!_img\ui_menu_en.gif" "!PATH_TEMP!\sp\!APP_NAME!\sp_jar2\img_2.gif" ^
		|| goto :error
	copy /Y "!APP_NAME!_img\ui_field.gif" "!PATH_TEMP!\sp\!APP_NAME!\sp_jar2\img_7.gif" ^
		|| goto :error
	copy /Y "!APP_NAME!_img\chipicon.gif" "!PATH_TEMP!\sp\!APP_NAME!\sp_jar2\img_8.gif" ^
		|| goto :error
	copy /Y "!APP_NAME!_img\app_icon.gif" "!PATH_TEMP!\bin\!APP_NAME!\icon160.gif" ^
		|| goto :error
	copy /Y "!APP_NAME!_img\app_icon_med.gif" "!PATH_TEMP!\bin\!APP_NAME!\icon96.gif" ^
		|| goto :error
	copy /Y "!APP_NAME!_img\title.gif" "!PATH_TEMP!\bin\!APP_NAME!\data\new\img\2.gif" ^
		|| goto :error
	copy /Y "!APP_NAME!_img\haikei.dat" "!PATH_TEMP!\bin\!APP_NAME!\data\new\haikei.dat" ^
		|| goto :error

	rem Delete unused images from scratchpad
	copy /Y "!APP_NAME!_img\dummy.gif" "!PATH_TEMP!\sp\!APP_NAME!\sp_jar3\img_0.gif" ^
		|| goto :error
	copy /Y "!APP_NAME!_img\dummy.gif" "!PATH_TEMP!\sp\!APP_NAME!\sp_jar3\img_1.gif" ^
		|| goto :error

	echo Building image files...
	python "tools\make_img.py" ^
		"!APP_NAME!_img\ui_battle.img.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar0\img_57.bin" ^
		|| goto :error
	python "tools\make_img.py" ^
		"!APP_NAME!_img\ui_menu_en.img.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar0\img_58.bin" ^
		|| goto :error
	python "tools\make_img.py" ^
		"!APP_NAME!_img\ui_field.img.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar0\img_63.bin" ^
		|| goto :error

	echo Building chip ABCDE sort...
	python "tools\set_chip_abcde.py" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar23.dat" ^
		"chip_abcde_!APP_NAME!.txt" ^
		"!APP_NAME!" ^
		|| goto :error
)

echo Building dat files...
python "tools\make_multi_dat.py" ^
	"!PATH_TEMP!\sp\!APP_NAME!\sp_jar0" ^
	"!PATH_TEMP!\sp\!APP_NAME!\sp_jar0.dat" ^
	|| goto :error
python "tools\make_multi_dat.py" ^
	"!PATH_TEMP!\sp\!APP_NAME!\sp_jar2" ^
	"!PATH_TEMP!\sp\!APP_NAME!\sp_jar2.dat" ^
	|| goto :error

echo Compiling classes...
for %%f in ("!PATH_TEMP!\bin\!APP_NAME!\app\*.class") do (	
	"tools\krak2.exe" ^
		asm ^
		--out "!PATH_TEMP!\bin\!APP_NAME!\app\%%~nf.class" ^
		"!PATH_TEMP!\j\%%~nf.j" ^
		|| goto :error
)

if /I [%1]==[jp] (
	echo Building sp_jar11...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\sp_jar11.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar11.dat" ^
		--line-length 30 ^
		--line-count 3 ^
		--box-count 1 ^
		|| goto :error

	echo Building sp_jar15...
	python "tools\make_e.py" ^
		"!PATH_TEMP!\tpl\sp_jar15.tpl" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar15.dat" ^
		"" ^
		"!APP_NAME!" ^
		--common ^
		|| goto :error

	for /L %%i in (3, 1, 9) do (
		echo Building scenario_%%i...
		python "tools\make_e.py" ^
			"!PATH_TEMP!\tpl\scenario_%%i.tpl" ^
			"!PATH_TEMP!\bin\!APP_NAME!\data\scenario\%%i\e.jar" ^
			"!PATH_TEMP!\bin\!APP_NAME!\data\scenario\%%i\s.dat" ^
			"!APP_NAME!" ^
			--scenario ^
			--make-multi-s-jar ^
			--make-e-jar ^
			|| goto :error
	)

	for %%i in (28, 44, 63) do (
		echo Building quest_%%i...
		python "tools\make_e.py" ^
			"!PATH_TEMP!\tpl\quest_%%i.tpl" ^
			"!PATH_TEMP!\bin\!APP_NAME!\data\quest\%%i\e.jar" ^
			"!PATH_TEMP!\bin\!APP_NAME!\data\quest\%%i\s.jar" ^
			"!APP_NAME!" ^
			--quest ^
			--make-s-jar ^
			--make-e-jar ^
			|| goto :error
	)
) else (
	echo Building new/sina_mes2...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\new_sina_mes2.txt" ^
		"!PATH_TEMP!\bin\!APP_NAME!\data\new\sina_mes2.dat" ^
		--line-length 30 ^
		--line-count 3 ^
		--box-count 1 ^
		|| goto :error

	echo Building new/sys_mes2...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\new_sys_mes2.txt" ^
		"!PATH_TEMP!\bin\!APP_NAME!\data\new\sys_mes2.dat" ^
		--line-length 30 ^
		--line-count 3 ^
		--box-count 1 ^
		|| goto :error

	echo Building quest/quest...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\quest_quest.txt" ^
		"!PATH_TEMP!\bin\!APP_NAME!\data\quest\quest.dat" ^
		--line-length 30 ^
		--line-count 3 ^
		--box-count 4 ^
		|| goto :error

	echo Building sp_jar11...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\sp_jar11.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar11.dat" ^
		--line-length 30 ^
		--line-count 3 ^
		--box-count 1 ^
		|| goto :error

	echo Building sp_jar12...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\sp_jar12.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar12.dat" ^
		--line-length 30 ^
		--line-count 2 ^
		--box-count 1 ^
		|| goto :error

	echo Building sp_jar13...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\sp_jar13.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar13.dat" ^
		--line-length 30 ^
		--line-count 2 ^
		--box-count 1 ^
		|| goto :error

	echo Building sp_jar15...
	python "tools\make_e.py" ^
		"!PATH_TEMP!\tpl\sp_jar15.tpl" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar15.dat" ^
		"" ^
		"!APP_NAME!" ^
		--common ^
		|| goto :error

	echo Building sp_jar19...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\sp_jar19.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar19.dat" ^
		--line-length 16 ^
		--line-count 1 ^
		--box-count 1 ^
		|| goto :error

	echo Building sp_jar22...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\sp_jar22.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar22.dat" ^
		--line-length 16 ^
		--line-count 1 ^
		--box-count 1 ^
		|| goto :error

	echo Building sp_jar29...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\sp_jar29.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar29.dat" ^
		--line-length 16 ^
		--line-count 1 ^
		--box-count 1 ^
		|| goto :error

	echo Building sp_jar35...
	python "tools\make_s.py" ^
		"!PATH_TEMP!\txt\sp_jar35.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar35.dat" ^
		--line-length 30 ^
		--line-count 3 ^
		--box-count 1 ^
		|| goto :error

	echo Building sp_jar37...
	python "tools\make_txt.py" ^
		"!PATH_TEMP!\txt\sp_jar37.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar37.dat" ^
		|| goto :error

	echo Building sp_jar38...
	python "tools\make_txt.py" ^
		"!PATH_TEMP!\txt\sp_jar38.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar38.dat" ^
		|| goto :error

	echo Building sp_jar40...
	python "tools\make_txt.py" ^
		"!PATH_TEMP!\txt\sp_jar40.txt" ^
		"!PATH_TEMP!\sp\!APP_NAME!\sp_jar40.dat" ^
		|| goto :error

	for /L %%i in (1, 1, 9) do (
		echo Building scenario_%%i...
		python "tools\make_e.py" ^
			"!PATH_TEMP!\tpl\scenario_%%i.tpl" ^
			"!PATH_TEMP!\bin\!APP_NAME!\data\scenario\%%i\e.jar" ^
			"!PATH_TEMP!\bin\!APP_NAME!\data\scenario\%%i\s.dat" ^
			"!APP_NAME!" ^
			--scenario ^
			--make-multi-s-jar ^
			--make-e-jar ^
			|| goto :error
	)

	for /L %%i in (1, 1, 64) do (
		echo Building quest_%%i...
		python "tools\make_e.py" ^
			"!PATH_TEMP!\tpl\quest_%%i.tpl" ^
			"!PATH_TEMP!\bin\!APP_NAME!\data\quest\%%i\e.jar" ^
			"!PATH_TEMP!\bin\!APP_NAME!\data\quest\%%i\s.jar" ^
			"!APP_NAME!" ^
			--quest ^
			--make-s-jar ^
			--make-e-jar ^
			|| goto :error
	)
)

echo Building !APP_NAME!.jar...
pushd "!PATH_TEMP!\bin\!APP_NAME!"
	"!PATH_7Z_ABS!\7z.exe" a "!PATH_TEMP_ABS!\bin\!APP_NAME!.jar"
popd
if !errorlevel! neq 0 goto :error
copy "!PATH_IN!\bin\!JAM_NAME!.jam" "!PATH_TEMP!\bin\!APP_NAME!.jam" || goto :error

echo Building !APP_NAME!.sp...
python "tools\build_sp.py" ^
	"!PATH_TEMP!\sp\!APP_NAME!.sp" ^
	"!PATH_TEMP!\sp\!APP_NAME!.sp" ^
	"!PATH_TEMP!\sp\!APP_NAME!" ^
	"!APP_NAME!" ^
	|| goto :error

echo Rebuilding cache...
python "tools\rebuild_cache.py" ^
	"!PATH_TEMP!\sp\!APP_NAME!.sp" ^
	"!PATH_TEMP!\bin\!APP_NAME!.jar" ^
	"!APP_NAME!" ^
	|| goto :error

echo Copy output...
if exist "!PATH_OUT!" rmdir "!PATH_OUT!" /S /Q || goto :error
if not exist "!PATH_OUT!" mkdir "!PATH_OUT!" || goto :error
if not exist "!PATH_OUT!\bin" mkdir "!PATH_OUT!\bin" || goto :error
if not exist "!PATH_OUT!\sp" mkdir "!PATH_OUT!\sp" || goto :error
copy "!PATH_TEMP!\bin\!APP_NAME!.jam" "!PATH_OUT!\bin\!APP_NAME!.jam" || goto :error
copy "!PATH_TEMP!\bin\!APP_NAME!.jar" "!PATH_OUT!\bin\!APP_NAME!.jar" || goto :error
copy "!PATH_TEMP!\sp\!APP_NAME!.sp" "!PATH_OUT!\sp\!APP_NAME!.sp" || goto :error

echo Generating patch...
python "tools\build_patch.py" ^
	"!PATH_IN!" ^
	"!PATH_OUT!" ^
	"!PATH_OUT!\!PATCH_NAME!.rpz" ^
	"!APP_NAME!" ^
	!PATCHER_JP! ^
	--license "license_lon.txt" ^
	--version "!PATCH_VERSION!" ^
	|| goto :error

:done
echo Done
exit /b 0

:error
echo Error
pause
exit /b 1
