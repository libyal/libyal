# Script that synchronizes bzip2.
#
# Version: 20261230

$$ExitSuccess = 0
$$ExitFailure = 1

Function ExtractTarGz($$Filename)
{
	$$SevenZip = "C:\Program Files\7-Zip\7z.exe"

	If (Test-Path $${SevenZip})
	{
		$$TarFilename = $${Filename} -Replace "\.gz$$",""

		Try
		{
			# Run 7z twice first to extract the .gz then the .tar

			# PowerShell will raise NativeCommandError if 7z writes to stdout or stderr
			# therefore 2>&1 is added and the output is stored in a variable.
			# The leading & and single quotes are necessary to compensate for the spaces in the path.
			$$Output = Invoke-Expression -Command "& '$${SevenZip}' -y x '$${Filename}' 2>&1"

			If ($${LASTEXITCODE} -ne 0)
			{
				Throw "7z failed with exit code $${LASTEXITCODE}: $${Output}"
			}
			$$Output = Invoke-Expression -Command "& '$${SevenZip}' -y x '$${TarFilename}' 2>&1"

			If ($${LASTEXITCODE} -ne 0)
			{
				Throw "7z failed with exit code $${LASTEXITCODE}: $${Output}"
			}
		}
		Finally
		{
			If (Test-Path $${TarFilename})
			{
				Remove-Item -Path $${TarFilename} -Force
			}
		}
	}
	ElseIf (Get-Command "tar.exe" -ErrorAction SilentlyContinue)
	{
		$$Output = Invoke-Expression -Command "tar.exe -xzf '$${Filename}' 2>&1"

		If ($${LASTEXITCODE} -ne 0)
		{
			Throw "tar.exe failed with exit code $${LASTEXITCODE}: $${Output}"
		}
	}
	Else
	{
		Write-Host "Missing 7z.exe." -foreground Red

		Exit $${ExitFailure}
	}
}

$$Version = "1.0.8"
$$Filename = "$${pwd}\bzip2-$${Version}.tar.gz"
$$Url = "https://sourceware.org/pub/bzip2/bzip2-$${Version}.tar.gz"
$$ExtractedPath = "bzip2-$${Version}"
$$DestinationPath = "..\bzip2"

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

		ExtractTarGz -Filename $${Filename}

		If (Test-Path $${ExtractedPath})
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
	Write-Error "Unable to download and extract: $${Url} after $${MaxAttempts} attempts."

	Exit $${ExitFailure}
}
If (Test-Path $${DestinationPath})
{
	Remove-Item -Path $${DestinationPath} -Force -Recurse
}
Move-Item $${ExtractedPath} $${DestinationPath}

Exit $${ExitSuccess}

