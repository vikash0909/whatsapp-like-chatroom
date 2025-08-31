# Makefile

.PHONY: all server client solo

# Define rules for each target

server:
	python3 server.py

client:
	python3 client.py

solo:
	python3 solo.py
