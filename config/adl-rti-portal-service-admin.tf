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
    "addFranchise" = {
      lambda_artifact_key = "add_franchise.zip"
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

    "deleteFranchise" = {
      lambda_artifact_key = "delete_franchise.zip"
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

    "updateFranchise" = {
      lambda_artifact_key = "update_franchise.zip"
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

    "getAllFranchises" = {
      lambda_artifact_key = "get_all_franchises.zip"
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

    "addProduct" = {
      lambda_artifact_key = "add_product.zip"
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

    "getAllProducts" = {
      lambda_artifact_key = "get_all_products.zip"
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

    "updateProduct" = {
      lambda_artifact_key = "update_product.zip"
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

    "deleteProduct" = {
      lambda_artifact_key = "delete_product.zip"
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

    "addBrand" = {
      lambda_artifact_key = "add_brand.zip"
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

    "deleteBrand" = {
      lambda_artifact_key = "delete_brand.zip"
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

    "updateBrand" = {
      lambda_artifact_key = "update_brand.zip"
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

    "getAllBrands" = {
      lambda_artifact_key = "get_all_brands.zip"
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

    "addTherapeuticArea" = {
      lambda_artifact_key = "add_therapeutic_area.zip"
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

    "getAllTherapeuticAreas" = {
      lambda_artifact_key = "get_all_therapeutic_areas.zip"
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

    "updateTherapeuticArea" = {
      lambda_artifact_key = "update_therapeutic_area.zip"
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

    "deleteTherapeuticArea" = {
      lambda_artifact_key = "delete_therapeutic_area.zip"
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

    "addUserTherapeuticArea" = {
      lambda_artifact_key = "add_user_therapeutic_area.zip"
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

    "deleteUserTherapeuticArea" = {
      lambda_artifact_key = "delete_user_therapeutic_area.zip"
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

    "addFunction" = {
      lambda_artifact_key = "add_function.zip"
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

    "getAllFunctions" = {
      lambda_artifact_key = "get_all_functions.zip"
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

    "updateFunction" = {
      lambda_artifact_key = "update_function.zip"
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

    "deleteFunction" = {
      lambda_artifact_key = "delete_function.zip"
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

    "addFunctionMembership" = {
      lambda_artifact_key = "add_function_membership.zip"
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

    "deleteFunctionMembership" = {
      lambda_artifact_key = "delete_function_membership.zip"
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

    "addUserRole" = {
      lambda_artifact_key = "add_user_role.zip"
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

    "deleteUserRole" = {
      lambda_artifact_key = "delete_user_role.zip"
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

    "addResearchPathway" = {
      lambda_artifact_key = "add_research_pathway.zip"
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

    "getAllResearchPathways" = {
      lambda_artifact_key = "get_all_research_pathways.zip"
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

    "updateResearchPathway" = {
      lambda_artifact_key = "update_research_pathway.zip"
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

    "deleteResearchPathway" = {
      lambda_artifact_key = "delete_research_pathway.zip"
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

    "addDropdownValue" = {
      lambda_artifact_key = "add_dropdown_value.zip"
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

    "getAllDropdownValues" = {
      lambda_artifact_key = "get_all_dropdown_values.zip"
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

    "updateDropdownValue" = {
      lambda_artifact_key = "update_dropdown_value.zip"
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

    "deleteDropdownValue" = {
      lambda_artifact_key = "delete_dropdown_value.zip"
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
        addFranchiseLambda      = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addFranchise-${var.environment}/invocations"
        deleteFranchiseLambda   = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteFranchise-${var.environment}/invocations"
        updateFranchiseLambda   = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateFranchise-${var.environment}/invocations"
        getAllFranchisesLambda  = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getAllFranchises-${var.environment}/invocations"
        addProductLambda        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addProduct-${var.environment}/invocations"
        getAllProductsLambda    = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getAllProducts-${var.environment}/invocations"
        updateProductLambda     = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateProduct-${var.environment}/invocations"
        deleteProductLambda     = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteProduct-${var.environment}/invocations"
        addBrandLambda          = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addBrand-${var.environment}/invocations"
        deleteBrandLambda       = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteBrand-${var.environment}/invocations"
        updateBrandLambda       = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateBrand-${var.environment}/invocations"
        getAllBrandsLambda      = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getAllBrands-${var.environment}/invocations"
        addTherapeuticAreaLambda      = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addTherapeuticArea-${var.environment}/invocations"
        getAllTherapeuticAreasLambda  = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getAllTherapeuticAreas-${var.environment}/invocations"
        updateTherapeuticAreaLambda   = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateTherapeuticArea-${var.environment}/invocations"
        deleteTherapeuticAreaLambda   = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteTherapeuticArea-${var.environment}/invocations"
        addUserTherapeuticAreaLambda  = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addUserTherapeuticArea-${var.environment}/invocations"
        deleteUserTherapeuticAreaLambda = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteUserTherapeuticArea-${var.environment}/invocations"
        addFunctionLambda          = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addFunction-${var.environment}/invocations"
        getAllFunctionsLambda      = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getAllFunctions-${var.environment}/invocations"
        updateFunctionLambda       = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateFunction-${var.environment}/invocations"
        deleteFunctionLambda       = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteFunction-${var.environment}/invocations"
        addFunctionMembershipLambda = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addFunctionMembership-${var.environment}/invocations"
        deleteFunctionMembershipLambda = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteFunctionMembership-${var.environment}/invocations"
        addUserRoleLambda             = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addUserRole-${var.environment}/invocations"
        deleteUserRoleLambda          = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteUserRole-${var.environment}/invocations"
        addResearchPathwayLambda      = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addResearchPathway-${var.environment}/invocations"
        getAllResearchPathwaysLambda  = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getAllResearchPathways-${var.environment}/invocations"
        updateResearchPathwayLambda   = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateResearchPathway-${var.environment}/invocations"
        deleteResearchPathwayLambda   = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteResearchPathway-${var.environment}/invocations"
        addDropdownValueLambda        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addDropdownValue-${var.environment}/invocations"
        getAllDropdownValuesLambda    = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getAllDropdownValues-${var.environment}/invocations"
        updateDropdownValueLambda     = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateDropdownValue-${var.environment}/invocations"
        deleteDropdownValueLambda     = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteDropdownValue-${var.environment}/invocations"
        authorizerLambda        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-authorizer-${var.environment}/invocations"
      }
    }
  }
}
