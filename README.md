# For Developers

To run the api locally, use

```fastapi dev ./src/main.py ```


Or, alternatively, build the docker image using

```docker build -t optimise-cw . ```

and run with

```docker run -d --name optimise-cw -p 80:80 optimise-cw```

# For Users

The api (should) be deployed to "http://cloud-vm-42-246:80/", but this can only be accessed from within the DoC network.
Alternatively, build and deploy the docker image yourself, using:

```docker run -d --name optimise-cw -p 80:80 gitlab.doc.ic.ac.uk:4567/ac3822/optimise_my_cw:latest```

(ensure that you are properly authenticated using ```docker login gitlab.doc.ic.ac.uk:4567```)
