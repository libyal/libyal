#if defined( HAVE_LIBFUSE ) || defined( HAVE_LIBFUSE3 ) || defined( HAVE_LIBOSXFUSE )
	if( option_extended_options != NULL )
	{
#if defined( HAVE_LIBFUSE3 )
		/* Note fuse_opt_add_arg may fail with:
		 * fuse_opt_add_arg: Assertion `!args->argv || args->allocated' failed.
		 */
		${mount_tool_name}_fuse_arguments.argc = 0;
		${mount_tool_name}_fuse_arguments.argv = NULL;
#endif
		/* This argument is required but ignored
		 */
		if( fuse_opt_add_arg(
		     &${mount_tool_name}_fuse_arguments,
		     "" ) != 0 )
		{
			fprintf(
			 stderr,
			 "Unable add fuse arguments.\n" );

			goto on_error;
		}
		if( fuse_opt_add_arg(
		     &${mount_tool_name}_fuse_arguments,
		     "-o" ) != 0 )
		{
			fprintf(
			 stderr,
			 "Unable add fuse arguments.\n" );

			goto on_error;
		}
		if( fuse_opt_add_arg(
		     &${mount_tool_name}_fuse_arguments,
		     option_extended_options ) != 0 )
		{
			fprintf(
			 stderr,
			 "Unable add fuse arguments.\n" );

			goto on_error;
		}
	}
	if( memory_set(
	     &${mount_tool_name}_fuse_operations,
	     0,
	     sizeof( struct fuse_operations ) ) == NULL )
	{
		fprintf(
		 stderr,
		 "Unable to clear fuse operations.\n" );

		goto on_error;
	}
	${mount_tool_name}_fuse_operations.open       = &mount_fuse_open;
	${mount_tool_name}_fuse_operations.read       = &mount_fuse_read;
	${mount_tool_name}_fuse_operations.release    = &mount_fuse_release;
