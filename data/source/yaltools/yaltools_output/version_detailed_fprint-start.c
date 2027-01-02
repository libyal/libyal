
/* Prints the detailed version information
 */
void ${tools_name}_output_version_detailed_fprint(
      FILE *stream,
      const char *program )
{
	if( stream == NULL )
	{
		return;
	}
	if( program == NULL )
	{
		return;
	}
	fprintf(
	 stream,
	 "%s %s (${library_name} %s",
	 program,
	 ${library_name:upper_case}_VERSION_STRING,
	 ${library_name:upper_case}_VERSION_STRING );
