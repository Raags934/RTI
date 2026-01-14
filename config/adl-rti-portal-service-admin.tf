variable "defaults_lambda" {
  type        = any
  description = "Lambda default options"
  default = {
    lambda_handler     = "main.lambda_handler"
    lambda_runtime     = "python3.10"
    lambda_timeout     = 900
    lambda_memory_size = 1024
    lambda_loglevel    = "INFO"
    attach_to_vpc      = true
  }
}

locals {
  name       = "adl-rti-portal-service-admin"
  short_name = "rti-admin"
  custom_locals = {
    secretname_api = {
      "${var.environment}" = "adl-rti-admin-apikey-${var.environment}"
    }
  }

  secrets_from_aws_to_read = [local.custom_locals.secretname_api[var.environment]]
  lambdas = {
    "franchises" = {
      lambda_artifact_key = "franchises.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "products" = {
      lambda_artifact_key = "products.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "brands" = {
      lambda_artifact_key = "brands.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "therapeuticAreas" = {
      lambda_artifact_key = "therapeutic_areas.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "functions" = {
      lambda_artifact_key = "functions.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "userRoles" = {
      lambda_artifact_key = "user_roles.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "researchPathways" = {
      lambda_artifact_key = "research_pathways.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "dropdownValues" = {
      lambda_artifact_key = "dropdown_values.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "authorizer" = {
      lambda_artifact_key = "authorizer.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      secrets_from_aws    = [local.custom_locals.secretname_api[var.environment]]
      lambda_memory_size  = 256
      lambda_environment_variables = {
        SECRET_NAME  = local.secrets_from_aws[local.custom_locals.secretname_api[var.environment]].name
        SECRET_PARAM = "xapikey"
      }
      lambda_handler = "src/lambdas/authorizer/main.lambda_handler"
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
    }
  }

  apigwsv1 = {
    "apigw1" = {
      api_domain_name                = var.certificate_name
      create_friendly_api_r53_record = false
      api_spec_name                  = "${local.name}.yml"

      api_spec_vars = {
        franchisesLambda        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-franchises-${var.environment}/invocations"
        productsLambda          = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-products-${var.environment}/invocations"
        brandsLambda            = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-brands-${var.environment}/invocations"
        therapeuticAreasLambda  = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-therapeuticAreas-${var.environment}/invocations"
        functionsLambda         = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-functions-${var.environment}/invocations"
        userRolesLambda         = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-userRoles-${var.environment}/invocations"
        researchPathwaysLambda  = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-researchPathways-${var.environment}/invocations"
        dropdownValuesLambda    = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-dropdownValues-${var.environment}/invocations"
        authorizerLambda        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-authorizer-${var.environment}/invocations"
      }
    }
  }
}
