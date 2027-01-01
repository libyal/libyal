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

#if !defined( _${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS_H )
#define _${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS_H

#include <common.h>

#if defined( __cplusplus )
extern "C" {
#endif

#if defined( HAVE_MEMORY_TESTS )

/* Function hooks only support aarch64, x86 or x86-64 architectures
 */
#if defined( __aarch64__ ) || defined( __x86__ ) || defined( __x86_64__ )

/* Function hooks cannot be used in combination with DLLs or CygWin
 */
#if !defined( ${library_name:upper_case}_DLL_IMPORT ) && !defined( __CYGWIN__ )

/* Function hooks require dlsym and cannot be used with clang
 */
#if defined( HAVE_GNU_DL_DLSYM ) && defined( __GNUC__ ) && !defined( __clang__ )

#define HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS	1

#endif /* defined( HAVE_GNU_DL_DLSYM ) && defined( __GNUC__ ) && !defined( __clang__ ) */
#endif /* !defined( ${library_name:upper_case}_DLL_IMPORT ) && !defined( __CYGWIN__ ) */
#endif /* defined( __aarch64__ ) || defined( __x86__ ) || defined( __x86_64__ ) */
#endif /* defined( HAVE_MEMORY_TESTS ) */

#if defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS )

extern int ${library_name_suffix}_test_fclose_attempts_before_fail;

extern int ${library_name_suffix}_test_fprintf_attempts_before_fail;

extern int ${library_name_suffix}_test_setvbuf_attempts_before_fail;

extern int ${library_name_suffix}_test_signal_attempts_before_fail;

#endif /* defined( HAVE_${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS ) */

#if defined( __cplusplus )
}
#endif

#endif /* !defined( _${library_name_suffix:upper_case}_TEST_FUNCTION_HOOKS_H ) */
