[Setup]
AppId=KlipperFleetMCP
AppName=Klipper MCP
AppVersion=1.0.0rc4
AppPublisher=Klipper MCP project
AppPublisherURL=https://github.com/khisanthax/Klipper-MCP
DefaultDirName={localappdata}\Programs\Klipper MCP
DefaultGroupName=Klipper MCP
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
WizardStyle=modern
OutputBaseFilename=Klipper-MCP-1.0.0rc4-Windows-x64
Compression=lzma2/fast
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
UsePreviousAppDir=yes
CreateUninstallRegKey=not IsQualification
UninstallDisplayIcon={app}\pythonw.exe
[Files]
Source: "{#Payload}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs
[Icons]
Name: "{group}\Klipper MCP"; Filename: "{app}\pythonw.exe"; Parameters: "-B -m installer"; WorkingDir: "{app}"
[Run]
Filename: "{app}\pythonw.exe"; Parameters: "-B -m installer"; WorkingDir: "{app}"; Description: "Open Klipper MCP to add a printer"; Flags: postinstall nowait skipifsilent
[Code]
function IsQualification: Boolean;
begin
 Result := ExpandConstant('{param:QUALIFY|0}') = '1';
end;
