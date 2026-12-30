# Script that synchronizes Windows versions of flex and bison.
#
# Version: 20261230

$$ExitSuccess = 0
$$ExitFailure = 1

Function ExtractZip($$Filename, $$Destination)
{
	# AppVeyor does not seem to support extraction using "native ZIP" so we use 7z instead.
	$$SevenZip = "C:\Program Files\7-Zip\7z.exe"

	If (-Not (Test-Path $${Destination}))
	{
		New-Item -ItemType directory -Path $${Destination} -Force | Out-Null
	}
	If (Test-Path $${SevenZip})
	{
		# PowerShell will raise NativeCommandError if 7z writes to stdout or stderr
		# therefore 2>&1 is added and the output is stored in a variable.
		# The leading & and single quotes are necessary to compensate for the spaces in the path.
		$$Output = Invoke-Expression -Command "& '$${SevenZip}' -y '-o$${Destination}' x '$${Filename}' 2>&1"

		If ($${LASTEXITCODE} -ne 0)
		{
			Throw "7z failed with exit code $${LASTEXITCODE}: $${Output}"
		}
	}
	ElseIf (Get-Command "Expand-Archive" -ErrorAction SilentlyContinue)
	{
		Expand-Archive -Path $${Filename} -DestinationPath "$${Destination}" -Force -ErrorAction Stop
	}
	Else
	{
		$$Shell = New-Object -ComObject Shell.Application
		$$Archive = $${Shell}.NameSpace($${Filename})
		$$Directory = $${Shell}.Namespace($${Destination})

		ForEach($$FileEntry in $${Archive}.items())
		{
			$${Directory}.CopyHere($${FileEntry})
		}
	}
}

$$Version = "2.5.25"
$$Filename = "$${pwd}\win_flex_bison-$${Version}.zip"
$$Url = "https://github.com/lexxmark/winflexbison/releases/download/v$${Version}/win_flex_bison-$${Version}.zip"
$$ExtractedPath = "win_flex_bison-$${Version}"
$$DestinationPath = "..\win_flex_bison"

$$MaxAttempts = 3
$$RetryDelay = 5
$$Extracted = $$False
$$ProgressPreference = 'SilentlyContinue'

For ($$Attempt = 1; $${Attempt} -le $${MaxAttempts}; $$Attempt++)
{
	If (Test-Path $${Filename})
	{
		Remove-Item -Path $${Filename} -Force
	}
	If (Test-Path $${ExtractedPath})
	{
		Remove-Item -Path $${ExtractedPath} -Force -Recurse
	}
	Try
	{
		Invoke-WebRequest -Uri $${Url} -OutFile $${Filename} -ErrorAction Stop

		ExtractZip -Filename $${Filename} -Destination "$${pwd}\$${ExtractedPath}"

		If (Test-Path "$${ExtractedPath}\*")
		{
			$$Extracted = $$True
		}
	}
	Catch
	{
		Write-Warning "Attempt $${Attempt} of $${MaxAttempts} failed: $$_"

		If (Test-Path $${ExtractedPath})
		{
			Remove-Item -Path $${ExtractedPath} -Force -Recurse
		}
	}
	If (Test-Path $${Filename})
	{
		Remove-Item -Path $${Filename} -Force
	}
	If ($${Extracted})
	{
		Break
	}
	If ($${Attempt} -lt $${MaxAttempts})
	{
		Write-Warning "Missing extracted path: $${ExtractedPath}, retrying in $${RetryDelay} seconds..."

		Start-Sleep -Seconds $${RetryDelay}
	}
}
If (-Not $${Extracted})
{
	If (Test-Path $${ExtractedPath})
	{
		Remove-Item -Path $${ExtractedPath} -Force -Recurse
	}
	Write-Error "Unable to download and extract: $${Url} after $${MaxAttempts} attempts."

	Exit $${ExitFailure}
}
If (Test-Path $${DestinationPath})
{
	Remove-Item -Path $${DestinationPath} -Force -Recurse
}
Move-Item $${ExtractedPath} $${DestinationPath}

Exit $${ExitSuccess}

