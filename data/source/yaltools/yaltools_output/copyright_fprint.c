
/* Prints the copyright information
 */
void ${tools_name}_output_copyright_fprint(
      FILE *stream )
{
	if( stream == NULL )
	{
		return;
	}
	fprintf(
	 stream,
	 _( "Copyright (C) ${copyright}, %s.\n" ),
	 _( "${tools_author_names}" ) );

	fprintf(
	 stream,
	 _( "This is free software; see the source for copying conditions. There is NO\n"
	    "warranty; not even for MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.\n" ) );

	fprintf(
	 stream,
	 _( "Report issues via: %s\n" ),
	 PACKAGE_BUGREPORT );
}
