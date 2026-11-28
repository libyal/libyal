	PyGILState_Release(
	 gil_state );

#if PY_MAJOR_VERSION >= 3
	return( module );
#else
	return;
#endif

on_error:
	PyGILState_Release(
	 gil_state );

	Py_DecRef(
	 module );

#if PY_MAJOR_VERSION >= 3
	return( NULL );
#else
	return;
#endif
}

