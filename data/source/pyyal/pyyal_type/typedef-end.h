#if defined( Py_GIL_DISABLED )
	/* Mutex
	 */
	PyMutex mutex;
#endif
};

extern PyMethodDef ${python_module_name}_${type_name}_object_methods[];
extern PyTypeObject ${python_module_name}_${type_name}_type_object;

