
/* Prints the version information
 */
void ${tools_name}_output_version_fprint(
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
	 "%s %s\n\n",
	 program,
	 ${library_name:upper_case}_VERSION_STRING );
}
