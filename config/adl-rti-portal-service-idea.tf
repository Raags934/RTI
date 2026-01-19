variable "defaults_lambda" {
  type = any
  description = "Lambda default options"
  default = {
    lambda_handler  = "main.lambda_handler"
    lambda_runtime  = "python3.10"
    lambda_timeout = 900
    lambda_memory_size = 1024
    lambda_loglevel    = "INFO"
    attach_to_vpc      = true
  }
}

locals {
  name  = "adl-rti-portal-service-idea"
  short_name = "rti"
  custom_locals = {
    secretname_api = {
      "${var.environment}" = "adl-rti-idea-apikey-${var.environment}"
    }
  }

  secrets_from_aws_to_read = [local.custom_locals.secretname_api[var.environment]]
  lambdas = {
    "createIdea" = {
      lambda_artifact_key = "add_idea.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service = "apigateway"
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

    "getIdeas" = {
      lambda_artifact_key = "get_all_ideas.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service = "apigateway"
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

    "getIdeaById" = {
      lambda_artifact_key = "get_idea_by_id.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service = "apigateway"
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

    "updateIdea" = {
      lambda_artifact_key = "update_idea.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service = "apigateway"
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

    "deleteIdea" = {
      lambda_artifact_key = "delete_idea.zip"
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

    "addComment" = {
      lambda_artifact_key = "add_comment.zip"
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

    "getCommentsByEntity" = {
      lambda_artifact_key = "get_comments_by_entity.zip"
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

    "updateComment" = {
      lambda_artifact_key = "update_comment.zip"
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

    "deleteComment" = {
      lambda_artifact_key = "delete_comment.zip"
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

    "addStudyDetail" = {
      lambda_artifact_key = "add_study_detail.zip"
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

    "getStudyDetailsByIdea" = {
      lambda_artifact_key = "get_study_details_by_idea.zip"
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

    "updateStudyDetail" = {
      lambda_artifact_key = "update_study_detail.zip"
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

    "deleteStudyDetail" = {
      lambda_artifact_key = "delete_study_detail.zip"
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

    "createDraftStudyDetail" = {
      lambda_artifact_key = "create_draft_study_detail.zip"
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

    "updateStudyDetailNeedInfo" = {
      lambda_artifact_key = "update_study_detail_need_info.zip"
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

    "exportIdea" = {
      lambda_artifact_key = "export_idea.zip"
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

    "createDraftIdea" = {
      lambda_artifact_key = "create_draft_idea.zip"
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

    "updateIdeaReviewed" = {
      lambda_artifact_key = "update_idea_reviewed.zip"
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

    "updateIdeaAssessed" = {
      lambda_artifact_key = "update_idea_assessed.zip"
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

    "updateIdeaHarmonization" = {
      lambda_artifact_key = "update_idea_harmonization.zip"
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

    "updateIdeaDataChecker" = {
      lambda_artifact_key = "update_idea_data_checker.zip"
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

    "updateIdeaProductPrioritization" = {
      lambda_artifact_key = "update_idea_product_prioritization.zip"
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

    "updateIdeaTAPrioritization" = {
      lambda_artifact_key = "update_idea_ta_prioritization.zip"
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

    "updateIdeaFunding" = {
      lambda_artifact_key = "update_idea_funding.zip"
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

    "updateIdeaNonFunding" = {
      lambda_artifact_key = "update_idea_non_funding.zip"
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

    "updateIdeaNeedInfo" = {
      lambda_artifact_key = "update_idea_need_info.zip"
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

    "updateIdeaAbandon" = {
      lambda_artifact_key = "update_idea_abandon.zip"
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

    "updateIdeaReset" = {
      lambda_artifact_key = "update_idea_reset.zip"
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

    "getUserDetails" = {
      lambda_artifact_key = "user_details.zip"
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

    "getAuditLogs" = {
      lambda_artifact_key = "audit_logs.zip"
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
      secrets_from_aws = [local.custom_locals.secretname_api[var.environment]]
      lambda_memory_size = 256
      lambda_environment_variables = {
        SECRET_NAME = local.secrets_from_aws[local.custom_locals.secretname_api[var.environment]].name
        SECRET_PARAM = "xapikey"
      }
      lambda_handler = "src/lambdas/authorizer/main.lambda_handler"
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
    }
  }

  apigwsv1 = {
    "apigw1" = {
      api_domain_name = var.certificate_name
      create_friendly_api_r53_record = false
      api_spec_name = "${local.name}.yml"
      binary_media_types = [
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
      ]

      api_spec_vars = {
        createIdea        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-createIdea-${var.environment}/invocations"
        getIdeas          = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getIdeas-${var.environment}/invocations"
        updateIdea        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdea-${var.environment}/invocations"
        getIdeaById       = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getIdeaById-${var.environment}/invocations"
        deleteIdea        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteIdea-${var.environment}/invocations"
        addComment        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addComment-${var.environment}/invocations"
        getCommentsByEntity = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getCommentsByEntity-${var.environment}/invocations"
        updateComment     = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateComment-${var.environment}/invocations"
        deleteComment     = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteComment-${var.environment}/invocations"
        addStudyDetail          = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-addStudyDetail-${var.environment}/invocations"
        getStudyDetailsByIdea   = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getStudyDetailsByIdea-${var.environment}/invocations"
        updateStudyDetail       = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateStudyDetail-${var.environment}/invocations"
        deleteStudyDetail       = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteStudyDetail-${var.environment}/invocations"
        createDraftStudyDetail  = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-createDraftStudyDetail-${var.environment}/invocations"
        updateStudyDetailNeedInfo = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateStudyDetailNeedInfo-${var.environment}/invocations"
        exportIdea        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-exportIdea-${var.environment}/invocations"
        createDraftIdea                = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-createDraftIdea-${var.environment}/invocations"
        updateIdeaReviewed             = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaReviewed-${var.environment}/invocations"
        updateIdeaAssessed             = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaAssessed-${var.environment}/invocations"
        updateIdeaHarmonization        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaHarmonization-${var.environment}/invocations"
        updateIdeaDataChecker          = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaDataChecker-${var.environment}/invocations"
        updateIdeaProductPrioritization = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaProductPrioritization-${var.environment}/invocations"
        updateIdeaTAPrioritization     = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaTAPrioritization-${var.environment}/invocations"
        updateIdeaFunding              = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaFunding-${var.environment}/invocations"
        updateIdeaNonFunding           = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaNonFunding-${var.environment}/invocations"
        updateIdeaNeedInfo             = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaNeedInfo-${var.environment}/invocations"
        updateIdeaAbandon              = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaAbandon-${var.environment}/invocations"
        updateIdeaReset                = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdeaReset-${var.environment}/invocations"
        getUserDetails    = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getUserDetails-${var.environment}/invocations"
        getAuditLogs      = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getAuditLogs-${var.environment}/invocations"
        authorizerLambda  = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-authorizer-${var.environment}/invocations"
      }
    }
  }
}