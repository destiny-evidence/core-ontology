// The two libraries the form needs, bundled into one script (see README.md).
import { Parser, Store } from 'n3'
import rdf from 'rdf-ext'
import { Validator } from 'shacl-engine'
import { validations as sparqlValidations } from 'shacl-engine/sparql.js'

export { Parser, Store, rdf, Validator, sparqlValidations }
