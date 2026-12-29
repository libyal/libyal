/*
 * Library internationalization (i18n) functions test program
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

#include "../${library_name}/${library_name}_i18n.h"

#if defined( __GNUC__ ) && !defined( ${library_name:upper_case}_DLL_IMPORT )

#if defined( HAVE_GNU_DL_DLSYM ) && !defined( __clang__ ) && !defined( __CYGWIN__ )
#define HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK	1
#endif

#if defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK ) && defined( ENABLE_NLS ) && !defined( WINAPI ) && defined( HAVE_BINDTEXTDOMAIN )

static char *(*${library_name_suffix}_test_real_bindtextdomain)( const char *, const char * ) = NULL;
int ${library_name_suffix}_test_bindtextdomain_attempts_before_fail                           = -1;

/* Custom bindtextdomain for testing error cases
 * Returns the directory name if successful or NULL otherwise
 */
char *bindtextdomain(
       const char *domainname,
       const char *dirname )
{
	char *result = NULL;

	if( ${library_name_suffix}_test_real_bindtextdomain == NULL )
	{
		${library_name_suffix}_test_real_bindtextdomain = dlsym(
		${alignment_padding}                             RTLD_NEXT,
		${alignment_padding}                             "bindtextdomain" );

		if( ${library_name_suffix}_test_real_bindtextdomain == NULL )
		{
			return( NULL );
		}
	}
	if( ${library_name_suffix}_test_bindtextdomain_attempts_before_fail == 0 )
	{
		${library_name_suffix}_test_bindtextdomain_attempts_before_fail = -1;

		return( NULL );
	}
	else if( ${library_name_suffix}_test_bindtextdomain_attempts_before_fail > 0 )
	{
		${library_name_suffix}_test_bindtextdomain_attempts_before_fail--;
	}
	result = ${library_name_suffix}_test_real_bindtextdomain(
	          domainname,
	          dirname );

	return( result );
}

#endif /* defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK ) && defined( ENABLE_NLS ) && !defined( WINAPI ) && defined( HAVE_BINDTEXTDOMAIN ) */

/* Tests the ${library_name}_i18n_initialize function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_i18n_initialize(
     void )
{
	libcerror_error_t *error = NULL;
	int result               = 0;

#if defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK ) && defined( ENABLE_NLS ) && !defined( WINAPI ) && defined( HAVE_BINDTEXTDOMAIN )

	/* Test ${library_name}_i18n_initialize with bindtextdomain failing
	 * Must run before a successful call sets the initialized flag
	 */
	${library_name_suffix}_test_bindtextdomain_attempts_before_fail = 0;

	result = ${library_name}_i18n_initialize(
	          &error );

	if( ${library_name_suffix}_test_bindtextdomain_attempts_before_fail != -1 )
	{
		${library_name_suffix}_test_bindtextdomain_attempts_before_fail = -1;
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
#endif /* defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK ) && defined( ENABLE_NLS ) && !defined( WINAPI ) && defined( HAVE_BINDTEXTDOMAIN ) */

	/* Test regular cases
	 */
	result = ${library_name}_i18n_initialize(
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

	/* Test already initialized
	 */
	result = ${library_name}_i18n_initialize(
	          &error );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "error",
	 error );

	return( 1 );

on_error:
#if defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOK ) && defined( ENABLE_NLS ) && !defined( WINAPI ) && defined( HAVE_BINDTEXTDOMAIN )
	${library_name_suffix}_test_bindtextdomain_attempts_before_fail = -1;
#endif
	if( error != NULL )
	{
		libcerror_error_free(
		 &error );
	}
	return( 0 );
}

#endif /* defined( __GNUC__ ) && !defined( ${library_name:upper_case}_DLL_IMPORT ) */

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

#if defined( __GNUC__ ) && !defined( ${library_name:upper_case}_DLL_IMPORT )

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${library_name}_i18n_initialize",
	 ${library_name_suffix}_test_i18n_initialize );

#endif /* defined( __GNUC__ ) && !defined( ${library_name:upper_case}_DLL_IMPORT ) */

	return( EXIT_SUCCESS );

#if defined( __GNUC__ ) && !defined( ${library_name:upper_case}_DLL_IMPORT )

on_error:
	return( EXIT_FAILURE );

#endif
}
