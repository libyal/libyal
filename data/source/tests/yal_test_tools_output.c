/*
 * Tools output functions test program
 *
 * Copyright (C) ${copyright}, ${tests_authors}
 *
 * Refer to AUTHORS for acknowledgements.
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Lesser General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU Lesser General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

#include <common.h>
#include <file_stream.h>
#include <types.h>

#include <stdio.h>

#if defined( HAVE_IO_H ) || defined( WINAPI )
#include <io.h>
#endif

#if defined( HAVE_STDLIB_H ) || defined( WINAPI )
#include <stdlib.h>
#endif

#include "${library_name_suffix}_test_libcerror.h"
#include "${library_name_suffix}_test_macros.h"
#include "${library_name_suffix}_test_unused.h"

#include "../${library_name_suffix}tools/${library_name_suffix}tools_output.h"

/* Tests the ${library_name_suffix}tools_output_initialize function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_output_initialize(
     void )
{
	libcerror_error_t *error = NULL;
	int result               = 0;

	/* Test regular cases
	 */
	result = ${library_name_suffix}tools_output_initialize(
	          _IONBF,
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

	/* Test error cases
	 */
	result = ${library_name_suffix}tools_output_initialize(
	          -1,
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 -1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "error",
	 error );

	libcerror_error_free(
	 &error );

	return( 1 );

on_error:
	if( error != NULL )
	{
		libcerror_error_free(
		 &error );
	}
	return( 0 );
}

/* Tests the ${library_name_suffix}tools_output_copyright_fprint function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_output_copyright_fprint(
     void )
{
	FILE *stream = NULL;

	/* Test error cases
	 */
	${library_name_suffix}tools_output_copyright_fprint(
	 NULL );

	/* Test regular cases
	 */
	stream = tmpfile();

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "stream",
	 stream );

	${library_name_suffix}tools_output_copyright_fprint(
	 stream );

	fclose(
	 stream );

	stream = NULL;

	return( 1 );

on_error:
	if( stream != NULL )
	{
		fclose(
		 stream );
	}
	return( 0 );
}

/* Tests the ${library_name_suffix}tools_output_version_fprint function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_output_version_fprint(
     void )
{
	FILE *stream = NULL;

	/* Test error cases
	 */
	${library_name_suffix}tools_output_version_fprint(
	 NULL,
	 "test" );

	/* Test regular cases
	 */
	stream = tmpfile();

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "stream",
	 stream );

	${library_name_suffix}tools_output_version_fprint(
	 stream,
	 NULL );

	${library_name_suffix}tools_output_version_fprint(
	 stream,
	 "test" );

	fclose(
	 stream );

	stream = NULL;

	return( 1 );

on_error:
	if( stream != NULL )
	{
		fclose(
		 stream );
	}
	return( 0 );
}

/* Tests the ${library_name_suffix}tools_output_version_detailed_fprint function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_output_version_detailed_fprint(
     void )
{
	FILE *stream = NULL;

	/* Test error cases
	 */
	${library_name_suffix}tools_output_version_detailed_fprint(
	 NULL,
	 "test" );

	/* Test regular cases
	 */
	stream = tmpfile();

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "stream",
	 stream );

	${library_name_suffix}tools_output_version_detailed_fprint(
	 stream,
	 NULL );

	${library_name_suffix}tools_output_version_detailed_fprint(
	 stream,
	 "test" );

	fclose(
	 stream );

	stream = NULL;

	return( 1 );

on_error:
	if( stream != NULL )
	{
		fclose(
		 stream );
	}
	return( 0 );
}

/* The main program
 */
#if defined( HAVE_WIDE_SYSTEM_CHARACTER )
int wmain(
     int argc ${library_name_suffix:upper_case}_TEST_ATTRIBUTE_UNUSED,
     wchar_t * const argv[] ${library_name_suffix:upper_case}_TEST_ATTRIBUTE_UNUSED )
#else
int main(
     int argc ${library_name_suffix:upper_case}_TEST_ATTRIBUTE_UNUSED,
     char * const argv[] ${library_name_suffix:upper_case}_TEST_ATTRIBUTE_UNUSED )
#endif
{
	${library_name_suffix:upper_case}_TEST_UNREFERENCED_PARAMETER( argc )
	${library_name_suffix:upper_case}_TEST_UNREFERENCED_PARAMETER( argv )

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${library_name_suffix}tools_output_initialize",
	 ${library_name_suffix}_test_tools_output_initialize );

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${library_name_suffix}tools_output_copyright_fprint",
	 ${library_name_suffix}_test_tools_output_copyright_fprint );

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${library_name_suffix}tools_output_version_fprint",
	 ${library_name_suffix}_test_tools_output_version_fprint );

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${library_name_suffix}tools_output_version_detailed_fprint",
	 ${library_name_suffix}_test_tools_output_version_detailed_fprint );

	return( EXIT_SUCCESS );

on_error:
	return( EXIT_FAILURE );
}

