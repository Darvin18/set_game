#define AppName "SET Game"
#define AppVersion "1.0"
#define AppExeName "SETGame.exe"

[Setup]
AppId={{7B2E4C1A-9F3D-4A8B-B5C6-1D2E3F4A5B6C}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=calculator_squad
DefaultDirName={localappdata}\Programs\SET Game
DefaultGroupName=SET Game
OutputDir=output
OutputBaseFilename=SET-Game-Setup-x64
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
Compression=lzma2
SolidCompression=yes
WizardStyle=modern stellar
SetupIconFile=set-game.ico
UninstallDisplayIcon={app}\set-game.ico

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
Source: "..\dist\SETGame\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "set-game.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\SET Game"; Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\set-game.ico"
Name: "{group}\Удалить SET Game"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Запустить SET Game"; Flags: nowait postinstall skipifsilent
