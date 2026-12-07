; LiberaPro - Guion de Inno Setup (crea el InstaladorLiberaPro.exe)
; Se compila desde crear_instalador.bat. Inno Setup es gratis:
; https://jrsoftware.org/isdl.php

[Setup]
AppName=LiberaPro
AppVersion=1.0.0
AppPublisher=Brailin
DefaultDirName={autopf}\LiberaPro
DefaultGroupName=LiberaPro
OutputBaseFilename=InstaladorLiberaPro
OutputDir=instalador
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear un acceso directo en el escritorio"; GroupDescription: "Accesos:"

[Files]
Source: "dist\LiberaPro.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "LEEME.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\LiberaPro"; Filename: "{app}\LiberaPro.exe"
Name: "{autodesktop}\LiberaPro"; Filename: "{app}\LiberaPro.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LiberaPro.exe"; Description: "Abrir LiberaPro ahora"; Flags: nowait postinstall skipifsilent
