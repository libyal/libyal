/*
 * Library notification functions test program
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

#if defined( HAVE_GNU_DL_DLSYM ) && defined( __GNUC__ )
#if !defined( __USE_GNU )
#define __USE_GNU
#define ${library_name_suffix:upper_case}_TEST_DEFINITION_GNU
#endif

#include <dlfcn.h>

#if defined( ${library_name_suffix:upper_case}_TEST_DEFINITION_GNU )
#undef __USE_GNU
#undef ${library_name_suffix:upper_case}_TEST_DEFINITION_GNU
#endif
#endif /* defined( HAVE_GNU_DL_DLSYM ) && defined( __GNUC__ ) */

#if defined( HAVE_STDLIB_H ) || defined( WINAPI )
#include <stdlib.h>
#endif

#include "${library_name_suffix}_test_libcerror.h"
#include "${library_name_suffix}_test_${library_name}.h"
#include "${library_name_suffix}_test_macros.h"
#include "${library_name_suffix}_test_unused.h"

#if defined( HAVE_GNU_DL_DLSYM ) && defined( __GNUC__ ) && !defined( __clang__ ) && !defined( __CYGWIN__ ) && !defined( ${library_name:upper_case}_DLL_IMPORT )
#define HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK	1
#endif

#if defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK )

static int (*${library_name_suffix}_test_real_fclose)( FILE * ) = NULL;
int ${library_name_suffix}_test_fclose_attempts_before_fail     = -1;

/* Custom fclose for testing error cases
 * Returns 0 if successful or EOF on error
 */
int fclose(
     FILE *stream )
{
	int result = 0;

	if( ${library_name_suffix}_test_real_fclose == NULL )
	{
		${library_name_suffix}_test_real_fclose = dlsym(
		${alignment_padding}                     RTLD_NEXT,
		${alignment_padding}                     "fclose" );

		if( ${library_name_suffix}_test_real_fclose == NULL )
		{
			return( EOF );
		}
	}
	if( ${library_name_suffix}_test_fclose_attempts_before_fail == 0 )
	{
		${library_name_suffix}_test_fclose_attempts_before_fail = -1;

		return( EOF );
	}
	else if( ${library_name_suffix}_test_fclose_attempts_before_fail > 0 )
	{
		${library_name_suffix}_test_fclose_attempts_before_fail--;
	}
	result = ${library_name_suffix}_test_real_fclose(
	          stream );

	return( result );
}

#endif /* defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK ) */

/* Tests the ${library_name}_notify_set_verbose function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_notify_set_verbose(
     void )
{
	/* Test invocation of function only
	 */
	${library_name}_notify_set_verbose(
	 0 );

	return( 1 );
}

/* Tests the ${library_name}_notify_set_stream function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_notify_set_stream(
     void )
{
	libcerror_error_t *error = NULL;
	int result               = 0;

	/* Test regular cases
	 */
	result = ${library_name}_notify_set_stream(
	          NULL,
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

#if defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK )

	/* Test error cases
	 */
	result = ${library_name}_notify_stream_open(
	          "notify_stream.log",
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

	${library_name_suffix}_test_fclose_attempts_before_fail = 0;

	result = ${library_name}_notify_set_stream(
	          NULL,
	          &error );

	if( ${library_name_suffix}_test_fclose_attempts_before_fail != -1 )
	{
		${library_name_suffix}_test_fclose_attempts_before_fail = -1;
	}
	else
	{
		${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
		 "result",
		 result,
		 -1 );

		${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
		 "error",
		 error );

		libcerror_error_free(
		 &error );
	}
	/* Close the stream left open by the failed close attempt
	 */
	result = ${library_name}_notify_stream_close(
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

#endif /* defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK ) */

	return( 1 );

on_error:
#if defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK )
	${library_name_suffix}_test_fclose_attempts_before_fail = -1;
#endif
	if( error != NULL )
	{
		libcerror_error_free(
		 &error );
	}
	return( 0 );
}

/* Tests the ${library_name}_notify_stream_open function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_notify_stream_open(
     void )
{
	libcerror_error_t *error = NULL;
	int result               = 0;

	/* Test regular cases
	 */
	result = ${library_name}_notify_stream_open(
	          "notify_stream.log",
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
	result = ${library_name}_notify_stream_open(
	          NULL,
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

	/* Clean up
	 */
	result = ${library_name}_notify_stream_close(
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

	return( 1 );

on_error:
	if( error != NULL )
	{
		libcerror_error_free(
		 &error );
	}
	return( 0 );
}

/* Tests the ${library_name}_notify_stream_close function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_notify_stream_close(
     void )
{
	libcerror_error_t *error = NULL;
	int result               = 0;

	/* Test regular cases
	 */
	result = ${library_name}_notify_stream_close(
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

#if defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK )

	/* Test error cases
	 */
	result = ${library_name}_notify_stream_open(
	          "notify_stream.log",
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

	${library_name_suffix}_test_fclose_attempts_before_fail = 0;

	result = ${library_name}_notify_stream_close(
	          &error );

	if( ${library_name_suffix}_test_fclose_attempts_before_fail != -1 )
	{
		${library_name_suffix}_test_fclose_attempts_before_fail = -1;
	}
	else
	{
		${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
		 "result",
		 result,
		 -1 );

		${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
		 "error",
		 error );

		libcerror_error_free(
		 &error );
	}
	/* Close the stream left open by the failed close attempt
	 */
	result = ${library_name}_notify_stream_close(
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

#endif /* defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK ) */

	return( 1 );

on_error:
#if defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK )
	${library_name_suffix}_test_fclose_attempts_before_fail = -1;
#endif
	if( error != NULL )
	{
		libcerror_error_free(
		 &error );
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
	 "${library_name}_notify_set_verbose",
	 ${library_name_suffix}_test_notify_set_verbose );

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${library_name}_notify_set_stream",
	 ${library_name_suffix}_test_notify_set_stream );

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${library_name}_notify_stream_open",
	 ${library_name_suffix}_test_notify_stream_open );

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${library_name}_notify_stream_close",
	 ${library_name_suffix}_test_notify_stream_close );

	return( EXIT_SUCCESS );

on_error:
	return( EXIT_FAILURE );
}
