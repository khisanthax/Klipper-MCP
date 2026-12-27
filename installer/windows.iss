[Setup]
AppId=KlipperFleetMCP
AppName=Klipper MCP
AppVersion={#Version}
AppPublisher=Klipper MCP project
AppPublisherURL=https://github.com/khisanthax/Klipper-MCP
DefaultDirName={localappdata}\Programs\Klipper MCP
DefaultGroupName=Klipper MCP
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
WizardStyle=modern
OutputBaseFilename=Klipper-MCP-{#Version}-Windows-x64
Compression=lzma2/fast
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
UsePreviousAppDir=yes
CreateUninstallRegKey=not IsQualification
UninstallDisplayIcon={app}\pythonw.exe
[Files]
Source: "{#Payload}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs
[InstallDelete]
; Remove only known files from earlier wheel metadata during an upgrade.
#define Prior "klipper_fleet_mcp-1.0.0rc4.dist-info"
Type: files; Name: "{app}\{#Prior}\METADATA"
Type: files; Name: "{app}\{#Prior}\RECORD"
Type: files; Name: "{app}\{#Prior}\entry_points.txt"
Type: files; Name: "{app}\{#Prior}\top_level.txt"
Type: files; Name: "{app}\{#Prior}\WHEEL"
Type: dirifempty; Name: "{app}\{#Prior}"
#define Previous "klipper_fleet_mcp-1.0.0rc5.dist-info"
Type: files; Name: "{app}\{#Previous}\METADATA"
Type: files; Name: "{app}\{#Previous}\RECORD"
Type: files; Name: "{app}\{#Previous}\entry_points.txt"
Type: files; Name: "{app}\{#Previous}\top_level.txt"
Type: files; Name: "{app}\{#Previous}\WHEEL"
Type: dirifempty; Name: "{app}\{#Previous}"
[Icons]
Name: "{group}\Klipper MCP"; Filename: "{app}\pythonw.exe"; Parameters: "-B -m installer"; WorkingDir: "{app}"
[Run]
Filename: "{app}\pythonw.exe"; Parameters: "-B -m installer"; WorkingDir: "{app}"; Description: "Open Klipper MCP to add a printer"; Flags: postinstall nowait skipifsilent
[Code]
function IsQualification: Boolean;
begin
 Result := ExpandConstant('{param:QUALIFY|0}') = '1';
end;
