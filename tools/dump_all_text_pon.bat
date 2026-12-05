@echo off
setlocal EnableDelayedExpansion

rem For PoN
echo Dumping CpCanvas
python tools\make_tpl_from_j.py ^
	"!PATH_TEMP!/j/CpCanvas.j" ^
	"CpCanvas" ^
	"--!APP_NAME!" ^
	--const_ids ^
		1846 1847 1848 1849 1850 1851 1852 1853 1854 1855 1856 1857 1858 1859 1860 1861 ^
		1862 1863 1864 1865 1866 2039 2040 2128 2129 2131 2142 2143 2144 2147 2149 2150 ^
		2151 2154 2155 2156 2157 2158 2159 2161 2188 2189 2190 2191 2192 2285 2286 2287 ^
		2459 2490 2491 2519 2520 2521 2525 2526 2555 2650 2651 2652 2653 2654 2655 2656 ^
		2657 2665 2666 2668 2669 2670 2671 2672 2673 2674 2675 2676 2677 2678 2679 2680 ^
		2681 2682 2683 2684 2685 2725 2726 2727 2728 2729 2730 2731 2732 2733 2734 2735 ^
		2736 2737 2738 2739 2740 2741 2742 2743 2744 2745 2746 2747 2748 2749 2750 2751 ^
		2752 2753 2754 2755 2756 2757 2758 2759 2760 2761 2762 2763 2764 2765 2766 2767 ^
		2768 2769 2770 2771 2772 2773 2774 2775 2776 2777 2778 2779 2780 2781 2782 2783 ^
		2784 2785 2786 2787 2788 2789 2790 2791 2792 2793 2794 2795 2796 2797 2798 2799 ^
		2800 2801 2802 2803 2804 2805 2806 2807 2808 2809 2810 2811 2812 2813 2814 2815 ^
		2816 2817 2818 2819 2820 2821 2822 2823 2824 2825 2826 2827 2828 2829 2830 2831 ^
		2832 2833 2834 2835 2836 2837 2838 2839 2840 2841 2842 2843 2844 2845 2846 2847 ^
		2848 2849 2850 2851 2852 2853 2854 2855 2856 2857 2858 2860 2861 2862 2863 2864 ^
		2865 2866 2867 2868 2869 2870 2871 2872 2873 2874 2875 2876 2877 2878 2879 2880 ^
		2881 2882 2883 2884 2885 2886 2887 2888 2889 2890 2891 2892 2893 2894 2895 2896 ^
		2897 2898 2899 2900 2901 2902 2903 2905 2906 2907 2908 2909 2910 2911 2912 2913 ^
		2914 2915 2916 2917 2918 2919 2920 2921 2922 ^
		2004 2006 2010 2011 2016 2018 2020 2021 2029 2032 2034 2035 2037 2134 2172 2173 ^
		2174 2530 2531 2532 2533 2535 2536 2537 2595 2596 2597 2607 2628 2629 2634 2635 ^
		2658 2701 2715 2934 ^
	1> "!PATH_TPL!/CpCanvas.tpl" ^
	|| goto :error

echo Dumping CpDataDownload
python tools\make_tpl_from_j.py ^
	"!PATH_TEMP!/j/CpDataDownload.j" ^
	"CpDataDownload" ^
	"--!APP_NAME!" ^
	--const_ids ^
		43 47 48 53 54 58 76 ^
	1> "!PATH_TPL!/CpDataDownload.tpl" ^
	|| goto :error

echo Dumping Mail
python tools\make_tpl_from_j.py ^
	"!PATH_TEMP!/j/Mail.j" ^
	"Mail" ^
	"--!APP_NAME!" ^
	--const_ids ^
		69 70 71 72 73 74 75 76 77 78 79 80 81 ^
	1> "!PATH_TPL!/Mail.tpl" ^
	|| goto :error

echo Dumping new/10mail_mes.dat
python tools\parse_e.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar14.dat" ^
	"!PATH_TEMP!/bin/!APP_NAME!/data/new/10mail_mes.dat" ^
	new_10mail_mes ^
	"--!APP_NAME!" ^
	--mail ^
	1> "!PATH_TPL!/new_10mail_mes.tpl"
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

echo Dumping sp_jar9.dat
python tools\parse_s.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar9.dat" ^
	"sp_jar9" ^
	--line-count 1 ^
	"--!APP_NAME!" ^
	1> "!PATH_TPL!/sp_jar9.tpl" ^
	|| goto :error
echo Dumping sp_jar10.dat
python tools\parse_e.py ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar14.dat" ^
	"!PATH_TEMP!/sp/!APP_NAME!/sp_jar10.dat" ^
	"sp_jar10" ^
	"--!APP_NAME!" ^
	--mail ^
	1> "!PATH_TPL!/sp_jar10.tpl"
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

for /L %%i in (1, 1, 8) do (
	echo Dumping scenario %%i
	python tools\parse_e.py ^
		--scenario ^
		"!PATH_TEMP!/bin/!APP_NAME!/data/scenario/%%i/e.jar" ^
		"!PATH_TEMP!/bin/!APP_NAME!/data/scenario/%%i/s.dat" ^
		"scenario_%%i" ^
		"--!APP_NAME!" ^
		"--replace_mail_ext" ^
		1> "!PATH_TPL!/scenario_%%i.tpl" ^
		|| goto :error
)

for /L %%i in (1, 1, 63) do (
	echo Dumping quest %%i
	python tools\parse_e.py ^
		--quest ^
		"!PATH_TEMP!/bin/!APP_NAME!/data/quest/%%i/e.jar" ^
		"!PATH_TEMP!/bin/!APP_NAME!/data/quest/%%i/s.jar" ^
		"quest_%%i" ^
		"--!APP_NAME!" ^
		"--replace_mail_ext" ^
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
