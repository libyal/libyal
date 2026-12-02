/*
 * Memory allocation functions for testing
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

#if defined( HAVE_STDLIB_H ) || defined( WINAPI )
#include <stdlib.h>
#endif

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

#include "${library_name_suffix}_test_memory.h"

#if defined( HAVE_${library_name_suffix:upper_case}_TEST_MEMORY )

static void *(*${library_name_suffix}_test_real_malloc)(size_t) = NULL;
int ${library_name_suffix}_test_malloc_attempts_before_fail     = -1;

/* Custom malloc for testing memory error cases
 * Note this function might fail if compiled with optimization
 * Returns a pointer to newly allocated data or NULL
 */
void *malloc(
       size_t size )
{
	void *ptr = NULL;

	if( ${library_name_suffix}_test_real_malloc == NULL )
	{
		${library_name_suffix}_test_real_malloc = dlsym(
		                     ${alignment_padding}RTLD_NEXT,
		                     ${alignment_padding}"malloc" );

		if( ${library_name_suffix}_test_real_malloc == NULL )
		{
			return( NULL );
		}
	}
	if( ${library_name_suffix}_test_malloc_attempts_before_fail == 0 )
	{
		${library_name_suffix}_test_malloc_attempts_before_fail = -1;

		return( NULL );
	}
	else if( ${library_name_suffix}_test_malloc_attempts_before_fail > 0 )
	{
		${library_name_suffix}_test_malloc_attempts_before_fail--;
	}
	ptr = ${library_name_suffix}_test_real_malloc(
	       size );

	return( ptr );
}

static void *(*${library_name_suffix}_test_real_memcpy)(void *, const void *, size_t) = NULL;
int ${library_name_suffix}_test_memcpy_attempts_before_fail                           = -1;

/* Custom memcpy for testing memory error cases
 * Note this function might fail if compiled with optimization and as a shared library
 * Returns a pointer to newly allocated data or NULL
 */
void *memcpy(
       void *destination,
       const void *source,
       size_t size )
{
	if( ${library_name_suffix}_test_real_memcpy == NULL )
	{
		${library_name_suffix}_test_real_memcpy = dlsym(
		                     ${alignment_padding}RTLD_NEXT,
		                     ${alignment_padding}"memcpy" );

		if( ${library_name_suffix}_test_real_memcpy == NULL )
		{
			return( NULL );
		}
	}
	if( ${library_name_suffix}_test_memcpy_attempts_before_fail == 0 )
	{
		${library_name_suffix}_test_memcpy_attempts_before_fail = -1;

		return( NULL );
	}
	else if( ${library_name_suffix}_test_memcpy_attempts_before_fail > 0 )
	{
		${library_name_suffix}_test_memcpy_attempts_before_fail--;
	}
	destination = ${library_name_suffix}_test_real_memcpy(
	               destination,
	               source,
	               size );

	return( destination );
}

static void *(*${library_name_suffix}_test_real_memset)(void *, int, size_t) = NULL;
int ${library_name_suffix}_test_memset_attempts_before_fail                  = -1;

/* Custom memset for testing memory error cases
 * Note this function might fail if compiled with optimization and as a shared library
 * Returns a pointer to newly allocated data or NULL
 */
void *memset(
       void *ptr,
       int constant,
       size_t size )
{
	if( ${library_name_suffix}_test_real_memset == NULL )
	{
		${library_name_suffix}_test_real_memset = dlsym(
		                     ${alignment_padding}RTLD_NEXT,
		                     ${alignment_padding}"memset" );

		if( ${library_name_suffix}_test_real_memset == NULL )
		{
			return( NULL );
		}
	}
	if( ${library_name_suffix}_test_memset_attempts_before_fail == 0 )
	{
		${library_name_suffix}_test_memset_attempts_before_fail = -1;

		return( NULL );
	}
	else if( ${library_name_suffix}_test_memset_attempts_before_fail > 0 )
	{
		${library_name_suffix}_test_memset_attempts_before_fail--;
	}
	ptr = ${library_name_suffix}_test_real_memset(
	       ptr,
	       constant,
	       size );

	return( ptr );
}

static void *(*${library_name_suffix}_test_real_realloc)(void *, size_t) = NULL;
int ${library_name_suffix}_test_realloc_attempts_before_fail             = -1;

/* Custom realloc for testing memory error cases
 * Note this function might fail if compiled with optimization
 * Returns a pointer to reallocated data or NULL
 */
void *realloc(
       void *ptr,
       size_t size )
{
	if( ${library_name_suffix}_test_real_realloc == NULL )
	{
		${library_name_suffix}_test_real_realloc = dlsym(
		                      ${alignment_padding}RTLD_NEXT,
		                      ${alignment_padding}"realloc" );

		if( ${library_name_suffix}_test_real_realloc == NULL )
		{
			return( NULL );
		}
	}
	if( ${library_name_suffix}_test_realloc_attempts_before_fail == 0 )
	{
		${library_name_suffix}_test_realloc_attempts_before_fail = -1;

		return( NULL );
	}
	else if( ${library_name_suffix}_test_realloc_attempts_before_fail > 0 )
	{
		${library_name_suffix}_test_realloc_attempts_before_fail--;
	}
	ptr = ${library_name_suffix}_test_real_realloc(
	       ptr,
	       size );

	return( ptr );
}

#endif /* defined( HAVE_${library_name_suffix:upper_case}_TEST_MEMORY ) */

