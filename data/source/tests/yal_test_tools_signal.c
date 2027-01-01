/*
 * Tools signal functions test program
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

#if defined( HAVE_STDLIB_H ) || defined( WINAPI )
#include <stdlib.h>
#endif

#include "${library_name_suffix}_test_function_hooks.h"
#include "${library_name_suffix}_test_libcerror.h"
#include "${library_name_suffix}_test_macros.h"
#include "${library_name_suffix}_test_unused.h"

#include "../${tools_name}/${tools_name}_signal.h"

void ${library_name_suffix}_test_tools_signal_handler_function(
      ${tools_name}_signal_t signal ${library_name_suffix:upper_case}_TEST_ATTRIBUTE_UNUSED )
{
	${library_name_suffix:upper_case}_TEST_UNREFERENCED_PARAMETER( signal )
}

#if defined( WINAPI )

/* Tests the ${tools_name}_signal_handler function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_signal_handler(
     void )
{
	BOOL result = 0;

	/* Test regular cases
	 */
	result = ${tools_name}_signal_handler(
	          CTRL_C_EVENT );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 (int) TRUE );

	result = ${tools_name}_signal_handler(
	          CTRL_LOGOFF_EVENT );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 (int) FALSE );

	return( 1 );

on_error:
	return( 0 );
}

#if defined( _MSC_VER )

	/* TODO add tests for ${tools_name}_signal_initialize_memory_debug
	 */

#endif /* defined( _MSC_VER ) */

#endif /* defined( WINAPI ) */

/* Tests the ${tools_name}_signal_attach function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_signal_attach(
     void )
{
	libcerror_error_t *error = NULL;
	int result               = 0;

	/* Test regular cases
	 */
	result = ${tools_name}_signal_attach(
	          ${library_name_suffix}_test_tools_signal_handler_function,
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
	result = ${tools_name}_signal_attach(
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

#if !defined( WINAPI ) && defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS )

	/* Test ${tools_name}_signal_attach with signal failing
	 */
	${library_name_suffix}_test_signal_attempts_before_fail = 0;

	result = ${tools_name}_signal_attach(
	          ${library_name_suffix}_test_tools_signal_handler_function,
	          &error );

	if( ${library_name_suffix}_test_signal_attempts_before_fail != -1 )
	{
		${library_name_suffix}_test_signal_attempts_before_fail = -1;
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
#endif /* !defined( WINAPI ) && defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS ) */

	return( 1 );

on_error:
	if( error != NULL )
	{
		libcerror_error_free(
		 &error );
	}
	return( 0 );
}

/* Tests the ${tools_name}_signal_detach function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_signal_detach(
     void )
{
	libcerror_error_t *error = NULL;
	int result               = 0;

	/* Test regular cases
	 */
	result = ${tools_name}_signal_attach(
	          ${library_name_suffix}_test_tools_signal_handler_function,
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

	result = ${tools_name}_signal_detach(
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

#if !defined( WINAPI ) && defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS )

	/* Test ${tools_name}_signal_detach with signal failing
	 */
	${library_name_suffix}_test_signal_attempts_before_fail = 0;

	result = ${tools_name}_signal_detach(
	          &error );

	if( ${library_name_suffix}_test_signal_attempts_before_fail != -1 )
	{
		${library_name_suffix}_test_signal_attempts_before_fail = -1;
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
	/* Restore the default signal handler
	 */
	result = ${tools_name}_signal_detach(
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );
#endif /* !defined( WINAPI ) && defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS ) */

	return( 1 );

on_error:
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

#if defined( WINAPI )

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${tools_name}_signal_handler",
	 ${library_name_suffix}_test_tools_signal_handler );

#if defined( _MSC_VER )

	/* TODO add tests for ${tools_name}_signal_initialize_memory_debug
	 */

#endif /* defined( _MSC_VER ) */

#endif /* defined( WINAPI ) */

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${tools_name}_signal_attach",
	 ${library_name_suffix}_test_tools_signal_attach );

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${tools_name}_signal_detach",
	 ${library_name_suffix}_test_tools_signal_detach );

	return( EXIT_SUCCESS );

on_error:
	return( EXIT_FAILURE );
}
