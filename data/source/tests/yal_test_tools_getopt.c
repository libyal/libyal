/*
 * Tools getopt functions test program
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
#include <memory.h>
#include <narrow_string.h>
#include <system_string.h>
#include <types.h>
#include <wide_string.h>

#include <stdio.h>

#if defined( __clang_analyzer__ )
#include <errno.h>
#endif

#if defined( HAVE_STDLIB_H ) || defined( WINAPI )
#include <stdlib.h>
#endif

#include "${library_name_suffix}_test_macros.h"
#include "${library_name_suffix}_test_unused.h"

#include "../${tools_name}/${tools_name}_getopt.h"

/* Test options containing an option with an argument, an option without an argument,
 * an option without help text and positional arguments
 */
static const ${tools_name}_option_t ${library_name_suffix}_test_tools_getopt_options1[] = {
	{ 'a', "alpha", "The alpha option" },
	{ 'b', NULL, "The beta option" },
	{ 'c', "charlie", NULL },
	{ 0, "source", "The source file" },
	{ 0, NULL, "The unnamed positional argument" } };

static const ${tools_name}_option_t ${library_name_suffix}_test_tools_getopt_options2[] = {
	{ 'a', "alpha_long_option_name", "The alpha option with a very long help description that wraps over multiple lines in usage output" },
	{ 'd', "delta_long_option_name", "The delta option" },
	{ 'e', "echo_long_option_name", "The echo option" },
	{ 'f', "foxtrot_long_option_name", "The foxtrot option" },
	{ 'g', "golf_long_option_name", "The golf option" },
	{ 'h', NULL, "Shows this help" },
	{ 'v', NULL, "Verbose output" },
	{ 'V', NULL, "Print version" },
	{ 0, "source", "The source file to process" },
	{ 0, "target_positional_argument_name_exceeding_width", "The target file to process" } };

#if !defined( HAVE_GETOPT )

static system_character_t *${library_name_suffix}_test_tools_getopt_arguments1[] = {
	(system_character_t *) _SYSTEM_STRING( "testprogram" ),
	(system_character_t *) _SYSTEM_STRING( "-a" ),
	(system_character_t *) _SYSTEM_STRING( "value1" ),
	(system_character_t *) _SYSTEM_STRING( "-avalue2" ),
	(system_character_t *) _SYSTEM_STRING( "-bh" ),
	(system_character_t *) _SYSTEM_STRING( "-b" ),
	(system_character_t *) _SYSTEM_STRING( "--" ),
	(system_character_t *) _SYSTEM_STRING( "source" ) };

static system_character_t *${library_name_suffix}_test_tools_getopt_arguments2[] = {
	(system_character_t *) _SYSTEM_STRING( "testprogram" ),
	(system_character_t *) _SYSTEM_STRING( "-z" ),
	(system_character_t *) _SYSTEM_STRING( "-:" ),
	(system_character_t *) _SYSTEM_STRING( "-?" ),
	(system_character_t *) _SYSTEM_STRING( "" ) };

static system_character_t *${library_name_suffix}_test_tools_getopt_arguments3[] = {
	(system_character_t *) _SYSTEM_STRING( "testprogram" ),
	(system_character_t *) _SYSTEM_STRING( "source" ) };

static system_character_t *${library_name_suffix}_test_tools_getopt_arguments4[] = {
	(system_character_t *) _SYSTEM_STRING( "testprogram" ),
	(system_character_t *) _SYSTEM_STRING( "-a" ) };

/* Tests the ${tools_name}_getopt function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_getopt(
     void )
{
	system_integer_t option = 0;
	int result              = 0;

	/* Test regular cases
	 */
	optind = 1;
	optarg = NULL;
	optopt = 0;

	option = ${tools_name}_getopt(
	          8,
	          ${library_name_suffix}_test_tools_getopt_arguments1,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) 'a' );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "optarg",
	 optarg );

	result = system_string_compare(
	          optarg,
	          _SYSTEM_STRING( "value1" ),
	          7 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	option = ${tools_name}_getopt(
	          8,
	          ${library_name_suffix}_test_tools_getopt_arguments1,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) 'a' );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "optarg",
	 optarg );

	result = system_string_compare(
	          optarg,
	          _SYSTEM_STRING( "value2" ),
	          7 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	option = ${tools_name}_getopt(
	          8,
	          ${library_name_suffix}_test_tools_getopt_arguments1,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) 'b' );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "optarg",
	 optarg );

	option = ${tools_name}_getopt(
	          8,
	          ${library_name_suffix}_test_tools_getopt_arguments1,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) 'h' );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NULL(
	 "optarg",
	 optarg );

	option = ${tools_name}_getopt(
	          8,
	          ${library_name_suffix}_test_tools_getopt_arguments1,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) 'b' );

	option = ${tools_name}_getopt(
	          8,
	          ${library_name_suffix}_test_tools_getopt_arguments1,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) ( (system_integer_t) -1 ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "optind",
	 optind,
	 7 );

	/* Test unknown option, colon, question mark and empty argument
	 */
	optind = 1;
	optarg = NULL;
	optopt = 0;

	option = ${tools_name}_getopt(
	          5,
	          ${library_name_suffix}_test_tools_getopt_arguments2,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) '?' );

	option = ${tools_name}_getopt(
	          5,
	          ${library_name_suffix}_test_tools_getopt_arguments2,
	          _SYSTEM_STRING( ":a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) '?' );

	option = ${tools_name}_getopt(
	          5,
	          ${library_name_suffix}_test_tools_getopt_arguments2,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) '?' );

	option = ${tools_name}_getopt(
	          5,
	          ${library_name_suffix}_test_tools_getopt_arguments2,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 -1 );

	/* Test non-option argument
	 */
	optind = 1;
	optarg = NULL;
	optopt = 0;

	option = ${tools_name}_getopt(
	          2,
	          ${library_name_suffix}_test_tools_getopt_arguments3,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) ( (system_integer_t) -1 ) );

	/* Test missing option argument and end of arguments
	 */
	optind = 1;
	optarg = NULL;
	optopt = 0;

	option = ${tools_name}_getopt(
	          2,
	          ${library_name_suffix}_test_tools_getopt_arguments4,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) ':' );

	option = ${tools_name}_getopt(
	          2,
	          ${library_name_suffix}_test_tools_getopt_arguments4,
	          _SYSTEM_STRING( "a:bh" ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "option",
	 (int) option,
	 (int) ( (system_integer_t) -1 ) );

	return( 1 );

on_error:
	return( 0 );
}

#endif /* !defined( HAVE_GETOPT ) */

/* Tests the ${tools_name}_getopt_wrapped_fprint function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_getopt_wrapped_fprint(
     void )
{
	char buffer[ 256 ];

	FILE *stream        = NULL;
	const char *text    = NULL;
	void *memset_result = NULL;
	size_t iterator     = 0;
	size_t read_count   = 0;
	size_t text_length  = 0;
	int number_of_lines = 0;
	int result          = 0;

	stream = tmpfile();

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "stream",
	 stream );

	/* Test error cases
	 */
	text        = "The quick brown fox";
	text_length = narrow_string_length(
	               text );

	${tools_name}_getopt_wrapped_fprint(
	 NULL,
	 80,
	 0,
	 "",
	 text,
	 text_length );

	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 0,
	 0,
	 "",
	 text,
	 text_length );

	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 -1,
	 0,
	 "",
	 text,
	 text_length );

	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 80,
	 -1,
	 "",
	 text,
	 text_length );

	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 80,
	 80,
	 "",
	 text,
	 text_length );

	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 80,
	 0,
	 "",
	 NULL,
	 0 );

	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 80,
	 0,
	 NULL,
	 text,
	 text_length );

	/* Test empty text
	 */
	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 80,
	 0,
	 "",
	 "",
	 0 );

	/* Test wrapping text without indentation
	 */
	text        = "The quick brown fox jumps over the lazy dog";
	text_length = narrow_string_length(
	               text );

	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 20,
	 0,
	 "",
	 text,
	 text_length );

	rewind(
	 stream );

#if defined( __clang_analyzer__ )
	(void) errno;
	errno = 0;
#endif
	memset_result = memory_set(
	                 buffer,
	                 0,
	                 sizeof( buffer ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "memset_result",
	 memset_result );

	read_count = file_stream_read(
	              stream,
	              buffer,
	              sizeof( buffer ) - 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_GREATER_THAN_INT(
	 "read_count",
	 (int) read_count,
	 0 );

	result = narrow_string_compare(
	          buffer,
	          "The quick brown fox",
	          19 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_UINT8(
	 "buffer[ 20 ]",
	 (uint8_t) buffer[ 20 ],
	 (uint8_t) '\n' );

	number_of_lines = 0;

	for( iterator = 0;
	     iterator < read_count;
	     iterator++ )
	{
		if( buffer[ iterator ] == '\n' )
		{
			number_of_lines++;
		}
	}
	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "number_of_lines",
	 number_of_lines,
	 3 );

	result = fclose(
	          stream );

	stream = NULL;

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	/* Test wrapping text with indentation and start line index
	 */
	stream = tmpfile();

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "stream",
	 stream );

	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 20,
	 4,
	 "\t",
	 text,
	 text_length );

	rewind(
	 stream );

	memset_result = memory_set(
	                 buffer,
	                 0,
	                 sizeof( buffer ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "memset_result",
	 memset_result );

	read_count = file_stream_read(
	              stream,
	              buffer,
	              sizeof( buffer ) - 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_GREATER_THAN_INT(
	 "read_count",
	 (int) read_count,
	 0 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_UINT8(
	 "buffer[ 17 ]",
	 (uint8_t) buffer[ 17 ],
	 (uint8_t) '\t' );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_UINT8(
	 "buffer[ 18 ]",
	 (uint8_t) buffer[ 18 ],
	 (uint8_t) ' ' );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_UINT8(
	 "buffer[ 21 ]",
	 (uint8_t) buffer[ 21 ],
	 (uint8_t) ' ' );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_UINT8(
	 "buffer[ 22 ]",
	 (uint8_t) buffer[ 22 ],
	 (uint8_t) 'f' );

	/* Test single-line text, single word without spaces and text containing a newline
	 */
	text        = "ExactTwentyCharWord";
	text_length = narrow_string_length(
	               text );

	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 20,
	 0,
	 "",
	 text,
	 text_length );

	text        = "The text with\na newline.";
	text_length = narrow_string_length(
	               text );

	${tools_name}_getopt_wrapped_fprint(
	 stream,
	 80,
	 0,
	 "",
	 text,
	 text_length );

	result = fclose(
	          stream );

	stream = NULL;

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	return( 1 );

on_error:
	if( stream != NULL )
	{
		fclose(
		 stream );
	}
	return( 0 );
}

/* Tests the ${tools_name}_getopt_usage_fprint function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_getopt_usage_fprint(
     void )
{
	char buffer[ 2048 ];

	FILE *stream        = NULL;
	char *search_result = NULL;
	void *memset_result = NULL;
	size_t read_count   = 0;
	int result          = 0;

	stream = tmpfile();

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "stream",
	 stream );

	/* Test error cases
	 */
	${tools_name}_getopt_usage_fprint(
	 NULL,
	 "testprogram",
	 "The description of the test program.",
	 ${library_name_suffix}_test_tools_getopt_options1,
	 (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options1 ) / sizeof( ${tools_name}_option_t ) ) );

	${tools_name}_getopt_usage_fprint(
	 stream,
	 NULL,
	 "The description of the test program.",
	 ${library_name_suffix}_test_tools_getopt_options1,
	 (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options1 ) / sizeof( ${tools_name}_option_t ) ) );

	${tools_name}_getopt_usage_fprint(
	 stream,
	 "testprogram",
	 "The description of the test program.",
	 NULL,
	 0 );

	/* Test regular cases
	 */
	${tools_name}_getopt_usage_fprint(
	 stream,
	 "testprogram",
	 NULL,
	 ${library_name_suffix}_test_tools_getopt_options1,
	 (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options1 ) / sizeof( ${tools_name}_option_t ) ) );

	${tools_name}_getopt_usage_fprint(
	 stream,
	 "testprogram",
	 "The description of the test program.",
	 ${library_name_suffix}_test_tools_getopt_options1,
	 0 );

	${tools_name}_getopt_usage_fprint(
	 stream,
	 "testprogram",
	 "The description of the test program.",
	 ${library_name_suffix}_test_tools_getopt_options1,
	 (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options1 ) / sizeof( ${tools_name}_option_t ) ) );

	${tools_name}_getopt_usage_fprint(
	 stream,
	 "testprogram",
	 "The description of the test program.",
	 ${library_name_suffix}_test_tools_getopt_options2,
	 (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options2 ) / sizeof( ${tools_name}_option_t ) ) );

	rewind(
	 stream );

#if defined( __clang_analyzer__ )
	(void) errno;
	errno = 0;
#endif
	memset_result = memory_set(
	                 buffer,
	                 0,
	                 sizeof( buffer ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "memset_result",
	 memset_result );

	read_count = file_stream_read(
	              stream,
	              buffer,
	              sizeof( buffer ) - 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_GREATER_THAN_INT(
	 "read_count",
	 (int) read_count,
	 0 );

	search_result = narrow_string_search_string(
	                 buffer,
	                 "Usage:",
	                 6 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "search_result",
	 search_result );

	search_result = narrow_string_search_string(
	                 buffer,
	                 "alpha",
	                 5 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "search_result",
	 search_result );

	search_result = narrow_string_search_string(
	                 buffer,
	                 "source",
	                 6 );

	${library_name_suffix:upper_case}_TEST_ASSERT_IS_NOT_NULL(
	 "search_result",
	 search_result );

	result = fclose(
	          stream );

	stream = NULL;

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	return( 1 );

on_error:
	if( stream != NULL )
	{
		fclose(
		 stream );
	}
	return( 0 );
}

/* Tests the ${tools_name}_getopt_get_options_string function
 * Returns 1 if successful or 0 if not
 */
int ${library_name_suffix}_test_tools_getopt_get_options_string(
     void )
{
	system_character_t options_string[ 16 ];

	size_t options_string_length = 0;
	int result                   = 0;

	/* Test error cases
	 */
	result = ${tools_name}_getopt_get_options_string(
	          NULL,
	          0,
	          options_string,
	          sizeof( options_string ) / sizeof( system_character_t ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 -1 );

	result = ${tools_name}_getopt_get_options_string(
	          ${library_name_suffix}_test_tools_getopt_options1,
	          (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options1 ) / sizeof( ${tools_name}_option_t ) ),
	          NULL,
	          0 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 -1 );

	result = ${tools_name}_getopt_get_options_string(
	          ${library_name_suffix}_test_tools_getopt_options1,
	          (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options1 ) / sizeof( ${tools_name}_option_t ) ),
	          options_string,
	          0 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 -1 );

	result = ${tools_name}_getopt_get_options_string(
	          ${library_name_suffix}_test_tools_getopt_options1,
	          (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options1 ) / sizeof( ${tools_name}_option_t ) ),
	          options_string,
	          1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 -1 );

	result = ${tools_name}_getopt_get_options_string(
	          ${library_name_suffix}_test_tools_getopt_options1,
	          (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options1 ) / sizeof( ${tools_name}_option_t ) ),
	          options_string,
	          2 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 -1 );

	result = ${tools_name}_getopt_get_options_string(
	          ${library_name_suffix}_test_tools_getopt_options1,
	          (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options1 ) / sizeof( ${tools_name}_option_t ) ),
	          options_string,
	          3 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 -1 );

	/* Test regular cases
	 */
	result = ${tools_name}_getopt_get_options_string(
	          ${library_name_suffix}_test_tools_getopt_options1,
	          (int) ( sizeof( ${library_name_suffix}_test_tools_getopt_options1 ) / sizeof( ${tools_name}_option_t ) ),
	          options_string,
	          sizeof( options_string ) / sizeof( system_character_t ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	options_string_length = system_string_length(
	                         options_string );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_SIZE(
	 "options_string_length",
	 options_string_length,
	 (size_t) 3 );

	result = system_string_compare(
	          options_string,
	          _SYSTEM_STRING( "a:b" ),
	          4 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 0 );

	result = ${tools_name}_getopt_get_options_string(
	          ${library_name_suffix}_test_tools_getopt_options1,
	          0,
	          options_string,
	          sizeof( options_string ) / sizeof( system_character_t ) );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_INT(
	 "result",
	 result,
	 1 );

	${library_name_suffix:upper_case}_TEST_ASSERT_EQUAL_UINT8(
	 "options_string[ 0 ]",
	 (uint8_t) options_string[ 0 ],
	 0 );

	return( 1 );

on_error:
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

#if !defined( HAVE_GETOPT )

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${tools_name}_getopt",
	 ${library_name_suffix}_test_tools_getopt );

#endif /* !defined( HAVE_GETOPT ) */

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${tools_name}_getopt_wrapped_fprint",
	 ${library_name_suffix}_test_tools_getopt_wrapped_fprint );

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${tools_name}_getopt_usage_fprint",
	 ${library_name_suffix}_test_tools_getopt_usage_fprint );

	${library_name_suffix:upper_case}_TEST_RUN(
	 "${tools_name}_getopt_get_options_string",
	 ${library_name_suffix}_test_tools_getopt_get_options_string );

	return( EXIT_SUCCESS );

on_error:
	return( EXIT_FAILURE );
}

