Option Explicit

Const SETTINGS_NAME = "settings.ini"

Dim fso, iniPath, current, label, prompt, answer

Set fso = CreateObject("Scripting.FileSystemObject")
iniPath = fso.BuildPath(fso.GetParentFolderName(WScript.ScriptFullName), SETTINGS_NAME)

current = ReadMaxQuality(iniPath)
If current Then
    label = "最高品質"
Else
    label = "標準品質"
End If

prompt = "現在の設定: " & label & vbCrLf & vbCrLf & _
         "[はい]  最高品質" & vbCrLf & _
         "   jpg=品質100 / webp=無劣化 / wav=24bit / m4a=ALAC(無劣化)" & vbCrLf & _
         "   mp3,aac=320kbps / ogg=最高品質" & vbCrLf & vbCrLf & _
         "[いいえ]  標準品質 (ファイルサイズ小)" & vbCrLf & _
         "   jpg=品質95 / webp=品質90 / 音声=192kbps前後" & vbCrLf & vbCrLf & _
         "[キャンセル]  変更しない"

answer = MsgBox(prompt, vbYesNoCancel + vbQuestion, ".conv 品質設定")

Select Case answer
    Case vbYes
        WriteMaxQuality iniPath, True
        MsgBox "最高品質に設定しました。", vbInformation, ".conv 品質設定"
    Case vbNo
        WriteMaxQuality iniPath, False
        MsgBox "標準品質に設定しました。", vbInformation, ".conv 品質設定"
End Select

Function ReadMaxQuality(path)
    Dim ts, line, pos, k, v
    ReadMaxQuality = True
    If Not fso.FileExists(path) Then Exit Function
    Set ts = fso.OpenTextFile(path, 1, False)
    Do Until ts.AtEndOfStream
        line = Trim(ts.ReadLine)
        If Len(line) > 0 Then
            If Left(line, 1) <> ";" And Left(line, 1) <> "#" Then
                pos = InStr(line, "=")
                If pos > 0 Then
                    k = LCase(Trim(Left(line, pos - 1)))
                    v = Trim(Mid(line, pos + 1))
                    If k = "maxquality" Then ReadMaxQuality = (v <> "0")
                End If
            End If
        End If
    Loop
    ts.Close
End Function

Sub WriteMaxQuality(path, flag)
    Dim ts, v
    If flag Then
        v = "1"
    Else
        v = "0"
    End If
    Set ts = fso.CreateTextFile(path, True, False)
    ts.WriteLine "; .conv settings (edit by hand or run quality.vbs)"
    ts.WriteLine "; MaxQuality=1 : max quality  (jpg q100 / webp lossless / wav 24bit / m4a ALAC / mp3,aac 320k / ogg q10)"
    ts.WriteLine "; MaxQuality=0 : standard     (jpg q95 / webp q90 / smaller audio files)"
    ts.WriteLine "MaxQuality=" & v
    ts.Close
End Sub
