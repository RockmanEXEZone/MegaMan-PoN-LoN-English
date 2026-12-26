@echo off

echo Building Krakatau...
pushd "tools\Krakatau"
cargo build --release || goto :error
popd
copy /Y "tools\Krakatau\target\release\krak2.exe" "tools\krak2.exe" || goto :error

echo Building TextPet...
pushd "tools\TextPet"
dotnet build --configuration Release -o publish || goto :error
popd
copy /Y "tools\TextPet\publish\TextPet.exe" "tools\TextPet.exe" || goto :error
copy /Y "tools\TextPet\publish\LibTextPet.dll" "tools\LibTextPet.dll" || goto :error

echo Installing Python dependencies...
pip install bsdiff4 fastcrc toml || goto :error

:done
popd
echo Done
exit /b 0

:error
popd
echo Error
pause
exit /b 1
