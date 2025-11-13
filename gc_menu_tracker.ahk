; Geodesic Dome Builder - Menu System Tracker
; AutoHotkey Script for tracking and controlling the menu system
; Version: 1.0

#NoEnv
#SingleInstance Force
SetWorkingDir %A_ScriptDir%

; Configuration
IniFile := A_ScriptDir . "\gc_menu_tracker.ini"
LogFile := A_ScriptDir . "\custommenufiles\menu_tracking.log"
PythonExe := "python"
MainScript := A_ScriptDir . "\main.py"

; Global variables
global MenuActive := false
global CurrentProfile := "default"
global SessionStart := A_Now
global EventCount := 0
global LastCommand := ""

; Initialize
GoSub, InitializeTracker

; ===========================
; Hotkeys
; ===========================

; Win+G: Launch Geodesic Dome Builder
#g::
    GoSub, LaunchDomeBuilder
return

; Win+Shift+G: Launch with profile selection
#+g::
    GoSub, LaunchWithProfile
return

; Win+Alt+G: Show tracking stats
#!g::
    GoSub, ShowTrackingStats
return

; Win+Ctrl+G: Reset tracking data
#^g::
    GoSub, ResetTracking
return

; Win+P: Quick profile switch
#p::
    GoSub, QuickProfileSwitch
return

; Win+B: Show information buckets
#b::
    GoSub, ShowBuckets
return

; Escape key when menu is active (graceful exit)
~Escape::
    if (MenuActive) {
        GoSub, LogEvent, "menu_exit_escape"
    }
return

; ===========================
; Subroutines
; ===========================

InitializeTracker:
    ; Create ini file if doesn't exist
    if !FileExist(IniFile) {
        IniWrite, default, %IniFile%, Settings, DefaultProfile
        IniWrite, 1, %IniFile%, Settings, TrackingEnabled
        IniWrite, 0, %IniFile%, Stats, TotalSessions
        IniWrite, 0, %IniFile%, Stats, TotalEvents
    }

    ; Create log file directory
    LogDir := A_ScriptDir . "\custommenufiles"
    if !FileExist(LogDir)
        FileCreateDir, %LogDir%

    ; Log initialization
    LogMessage("Tracker initialized")

    ; Show tooltip
    ToolTip, GC Menu Tracker Active (Win+G to launch)
    SetTimer, RemoveToolTip, 2000
return

LaunchDomeBuilder:
    MenuActive := true
    EventCount++

    ; Increment session counter
    IniRead, Sessions, %IniFile%, Stats, TotalSessions, 0
    Sessions++
    IniWrite, %Sessions%, %IniFile%, Stats, TotalSessions

    ; Log launch
    LogMessage("Launching Geodesic Dome Builder")
    LogEvent("launch", "profile=" . CurrentProfile)

    ; Launch Python script
    Run, %PythonExe% "%MainScript%", %A_ScriptDir%, , PID

    ; Store PID for tracking
    IniWrite, %PID%, %IniFile%, Runtime, LastPID

    ; Start background monitoring
    SetTimer, MonitorMenu, 5000

    ToolTip, Launching Geodesic Dome Builder...
    SetTimer, RemoveToolTip, 2000
return

LaunchWithProfile:
    ; Show profile selection menu
    Menu, ProfileMenu, Add, Default Profile, ProfileDefault
    Menu, ProfileMenu, Add, Quick Build, ProfileQuick
    Menu, ProfileMenu, Add, Advanced, ProfileAdvanced
    Menu, ProfileMenu, Add, Custom..., ProfileCustom
    Menu, ProfileMenu, Show
return

ProfileDefault:
    CurrentProfile := "default"
    GoSub, LaunchDomeBuilder
return

ProfileQuick:
    CurrentProfile := "quick_build"
    GoSub, LaunchDomeBuilder
return

ProfileAdvanced:
    CurrentProfile := "advanced"
    GoSub, LaunchDomeBuilder
return

ProfileCustom:
    InputBox, ProfileName, Custom Profile, Enter profile name:
    if !ErrorLevel {
        CurrentProfile := ProfileName
        GoSub, LaunchDomeBuilder
    }
return

QuickProfileSwitch:
    InputBox, NewProfile, Switch Profile, Current: %CurrentProfile%`nEnter new profile name:
    if !ErrorLevel {
        OldProfile := CurrentProfile
        CurrentProfile := NewProfile
        LogEvent("profile_switch", OldProfile . " -> " . NewProfile)
        ToolTip, Switched to profile: %NewProfile%
        SetTimer, RemoveToolTip, 2000
    }
return

ShowTrackingStats:
    ; Read stats from ini
    IniRead, Sessions, %IniFile%, Stats, TotalSessions, 0
    IniRead, Events, %IniFile%, Stats, TotalEvents, 0

    ; Calculate session duration
    Duration := A_Now
    EnvSub, Duration, %SessionStart%, Seconds
    DurationMin := Round(Duration / 60, 1)

    ; Format message
    StatsMsg := "=== GC Menu Tracker Stats ===`n`n"
    StatsMsg .= "Current Profile: " . CurrentProfile . "`n"
    StatsMsg .= "Total Sessions: " . Sessions . "`n"
    StatsMsg .= "Total Events: " . Events . "`n"
    StatsMsg .= "Session Duration: " . DurationMin . " minutes`n"
    StatsMsg .= "Events This Session: " . EventCount . "`n"

    MsgBox, 64, GC Menu Tracker, %StatsMsg%

    LogEvent("show_stats")
return

ShowBuckets:
    ; Show information buckets menu
    BucketsPath := A_ScriptDir . "\custommenufiles\buckets"

    if FileExist(BucketsPath) {
        Menu, BucketsMenu, Add, Context, OpenContext
        Menu, BucketsMenu, Add, Instructions, OpenInstructions
        Menu, BucketsMenu, Add, Patterns, OpenPatterns
        Menu, BucketsMenu, Add, Analysis, OpenAnalysis
        Menu, BucketsMenu, Add, Settings, OpenSettings
        Menu, BucketsMenu, Add, Seeds, OpenSeeds
        Menu, BucketsMenu, Add
        Menu, BucketsMenu, Add, Open Buckets Folder, OpenBucketsFolder
        Menu, BucketsMenu, Show
    } else {
        MsgBox, 48, GC Menu Tracker, Buckets directory not found: %BucketsPath%
    }
return

OpenContext:
    Run, explorer.exe "%A_ScriptDir%\custommenufiles\buckets\context"
return

OpenInstructions:
    Run, explorer.exe "%A_ScriptDir%\custommenufiles\buckets\instructions"
return

OpenPatterns:
    Run, explorer.exe "%A_ScriptDir%\custommenufiles\buckets\patterns"
return

OpenAnalysis:
    Run, explorer.exe "%A_ScriptDir%\custommenufiles\buckets\analysis"
return

OpenSettings:
    Run, explorer.exe "%A_ScriptDir%\custommenufiles\buckets\settings"
return

OpenSeeds:
    Run, explorer.exe "%A_ScriptDir%\custommenufiles\buckets\seeds"
return

OpenBucketsFolder:
    Run, explorer.exe "%A_ScriptDir%\custommenufiles\buckets"
return

ResetTracking:
    MsgBox, 4, Reset Tracking, Are you sure you want to reset all tracking data?
    IfMsgBox Yes
    {
        ; Reset counters
        IniWrite, 0, %IniFile%, Stats, TotalSessions
        IniWrite, 0, %IniFile%, Stats, TotalEvents
        EventCount := 0
        SessionStart := A_Now

        ; Archive old log
        if FileExist(LogFile) {
            ArchiveLog := A_ScriptDir . "\custommenufiles\menu_tracking_" . A_Now . ".log"
            FileCopy, %LogFile%, %ArchiveLog%
            FileDelete, %LogFile%
        }

        LogMessage("Tracking data reset")
        ToolTip, Tracking data reset
        SetTimer, RemoveToolTip, 2000
    }
return

MonitorMenu:
    ; Check if Python process is still running
    IniRead, PID, %IniFile%, Runtime, LastPID, 0

    if (PID != 0) {
        Process, Exist, %PID%
        if (ErrorLevel = 0) {
            ; Process ended
            MenuActive := false
            LogEvent("menu_closed")
            SetTimer, MonitorMenu, Off
        }
    }
return

LogEvent(EventType, EventData := "") {
    global EventCount, IniFile

    EventCount++

    ; Update total events
    IniRead, TotalEvents, %IniFile%, Stats, TotalEvents, 0
    TotalEvents++
    IniWrite, %TotalEvents%, %IniFile%, Stats, TotalEvents

    ; Log to file
    Timestamp := A_Now
    FormatTime, TimeStr, %Timestamp%, yyyy-MM-dd HH:mm:ss

    LogLine := TimeStr . " | " . EventType
    if (EventData != "")
        LogLine .= " | " . EventData

    FileAppend, %LogLine%`n, %LogFile%
}

LogMessage(Message) {
    Timestamp := A_Now
    FormatTime, TimeStr, %Timestamp%, yyyy-MM-dd HH:mm:ss
    LogLine := TimeStr . " | INFO | " . Message
    FileAppend, %LogLine%`n, %LogFile%
}

RemoveToolTip:
    ToolTip
    SetTimer, RemoveToolTip, Off
return

; ===========================
; Exit handler
; ===========================

ExitSub:
    LogMessage("Tracker shutting down")
    ExitApp
return

; ===========================
; Help
; ===========================

#h::
    HelpMsg := "=== GC Menu Tracker Hotkeys ===`n`n"
    HelpMsg .= "Win+G: Launch Geodesic Dome Builder`n"
    HelpMsg .= "Win+Shift+G: Launch with profile selection`n"
    HelpMsg .= "Win+Alt+G: Show tracking statistics`n"
    HelpMsg .= "Win+Ctrl+G: Reset tracking data`n"
    HelpMsg .= "Win+P: Quick profile switch`n"
    HelpMsg .= "Win+B: Show information buckets`n"
    HelpMsg .= "Win+H: Show this help`n"

    MsgBox, 64, GC Menu Tracker Help, %HelpMsg%
return
