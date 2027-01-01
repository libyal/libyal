/*
 * Function hooks for testing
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
#include <types.h>

#if defined( HAVE_SIGNAL_H )
#include <signal.h>
#endif

#if defined( HAVE_STDIO_H )
#include <stdio.h>
#endif

#if defined( HAVE_GNU_DL_DLSYM ) && defined( __GNUC__ )
#if !defined( __USE_GNU )
#define __USE_GNU
#define ${library_name_suffix:upper_case}_TEST_DEFINITION_GNU
#endif

#include <dlfcn.h>
#include <stdarg.h>

#if defined( ${library_name_suffix:upper_case}_TEST_DEFINITION_GNU )
#undef __USE_GNU
#undef ${library_name_suffix:upper_case}_TEST_DEFINITION_GNU
#endif
#endif /* defined( HAVE_GNU_DL_DLSYM ) && defined( __GNUC__ ) */

#include "${library_name_suffix}_test_function_hooks.h"

#if defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS )

#if defined( HAVE_GNU_DL_DLSYM ) && defined( __GNUC__ )

static int (*${library_name_suffix}_test_real_vfprintf)(FILE *, const char *, va_list) = NULL;
int ${library_name_suffix}_test_fprintf_attempts_before_fail                           = -1;

/* Custom fprintf for testing function error cases
 * Note this function might fail if compiled with optimization
 * Returns the number of characters printed or -1 on error
 */
int fprintf(
     FILE *stream,
     const char *format,
     ... )
{
	va_list argument_list;

	int result = 0;

	if( ${library_name_suffix}_test_real_vfprintf == NULL )
	{
		${library_name_suffix}_test_real_vfprintf = dlsym(
		                       ${alignment_padding}RTLD_NEXT,
		                       ${alignment_padding}"vfprintf" );

		if( ${library_name_suffix}_test_real_vfprintf == NULL )
		{
			return( -1 );
		}
	}
	if( ${library_name_suffix}_test_fprintf_attempts_before_fail == 0 )
	{
		${library_name_suffix}_test_fprintf_attempts_before_fail = -1;

		return( -1 );
	}
	else if( ${library_name_suffix}_test_fprintf_attempts_before_fail > 0 )
	{
		${library_name_suffix}_test_fprintf_attempts_before_fail--;
	}
	va_start(
	 argument_list,
	 format );

	result = ${library_name_suffix}_test_real_vfprintf(
	          stream,
	          format,
	          argument_list );

	va_end(
	 argument_list );

	return( result );
}

static int (*${library_name_suffix}_test_real_fclose)(FILE *) = NULL;
int ${library_name_suffix}_test_fclose_attempts_before_fail   = -1;

/* Custom fclose for testing function error cases
 * Note this function might fail if compiled with optimization
 * Returns 0 on success or EOF on error
 */
int fclose(
     FILE *stream )
{
	int result = 0;

	if( ${library_name_suffix}_test_real_fclose == NULL )
	{
		${library_name_suffix}_test_real_fclose = dlsym(
		                     ${alignment_padding}RTLD_NEXT,
		                     ${alignment_padding}"fclose" );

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

static int (*${library_name_suffix}_test_real_setvbuf)(FILE *, char *, int, size_t) = NULL;
int ${library_name_suffix}_test_setvbuf_attempts_before_fail                        = -1;

/* Custom setvbuf for testing function error cases
 * Note this function might fail if compiled with optimization
 * Returns 0 on success or non-zero on error
 */
int setvbuf(
     FILE *stream,
     char *buffer,
     int mode,
     size_t size )
{
	int result = 0;

	if( ${library_name_suffix}_test_real_setvbuf == NULL )
	{
		${library_name_suffix}_test_real_setvbuf = dlsym(
		                      ${alignment_padding}RTLD_NEXT,
		                      ${alignment_padding}"setvbuf" );

		if( ${library_name_suffix}_test_real_setvbuf == NULL )
		{
			return( -1 );
		}
	}
	if( ${library_name_suffix}_test_setvbuf_attempts_before_fail == 0 )
	{
		${library_name_suffix}_test_setvbuf_attempts_before_fail = -1;

		return( -1 );
	}
	else if( ${library_name_suffix}_test_setvbuf_attempts_before_fail > 0 )
	{
		${library_name_suffix}_test_setvbuf_attempts_before_fail--;
	}
	result = ${library_name_suffix}_test_real_setvbuf(
	          stream,
	          buffer,
	          mode,
	          size );

	return( result );
}

#if defined( HAVE_SIGNAL_H )

/* The type of a signal handler function
 */
typedef void (*${library_name_suffix}_test_sighandler_t)(int);

static ${library_name_suffix}_test_sighandler_t (*${library_name_suffix}_test_real_signal)(int, ${library_name_suffix}_test_sighandler_t) = NULL;
int ${library_name_suffix}_test_signal_attempts_before_fail                                                                                = -1;

/* Custom signal for testing function error cases
 * Note this function might fail if compiled with optimization
 * Returns the previous handler on success or SIG_ERR on error
 */
${library_name_suffix}_test_sighandler_t signal(
                    ${alignment_padding}int signum,
                    ${alignment_padding}${library_name_suffix}_test_sighandler_t handler )
{
	${library_name_suffix}_test_sighandler_t result = NULL;

	if( ${library_name_suffix}_test_real_signal == NULL )
	{
		${library_name_suffix}_test_real_signal = dlsym(
		                     ${alignment_padding}RTLD_NEXT,
		                     ${alignment_padding}"signal" );

		if( ${library_name_suffix}_test_real_signal == NULL )
		{
			return( SIG_ERR );
		}
	}
	if( ${library_name_suffix}_test_signal_attempts_before_fail == 0 )
	{
		${library_name_suffix}_test_signal_attempts_before_fail = -1;

		return( SIG_ERR );
	}
	else if( ${library_name_suffix}_test_signal_attempts_before_fail > 0 )
	{
		${library_name_suffix}_test_signal_attempts_before_fail--;
	}
	result = ${library_name_suffix}_test_real_signal(
	          signum,
	          handler );

	return( result );
}

#endif /* defined( HAVE_SIGNAL_H ) */
#endif /* defined( HAVE_GNU_DL_DLSYM ) && defined( __GNUC__ ) */
#endif /* defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS ) */
