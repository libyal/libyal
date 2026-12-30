
mkdir -p "$${TESTS_INPUT_DIRECTORY}/$${TEST_SET}"

for TEST_FILE in $${TEST_FILES}
do
	URL="https://raw.githubusercontent.com/${test_data_repository}/refs/heads/main/${test_data_path}/$${TEST_FILE}"

	FILE="$${TESTS_INPUT_DIRECTORY}/$${TEST_SET}/$${TEST_FILE}"

	if ! curl -L -f -sS --retry 2 --retry-delay 5 -o "$${FILE}" "$${URL}" || test ! -f "$${FILE}";
	then
		rm -f "$${FILE}"

		echo "Unable to download: $${URL}"
		exit 1
	fi
done
